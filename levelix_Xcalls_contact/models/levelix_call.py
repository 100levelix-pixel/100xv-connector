# -*- coding: utf-8 -*-
"""Qo'ng'iroqni KONTAKTga (`res.partner`) bog'lash + chatterga log (projects_call_recording uslubi).

`levelix.calls.call.ingest`ni kengaytiramiz: har upsertdan keyin — raqam bo'yicha
kontaktni topamiz (yo'q bo'lsa YARATAMIZ), holding bo'lsa holdingga yo'naltiramiz,
kontakt chatteriga bitta message (info + audio) post/yangilash. Yozuvlar kontaktning
"Call Recordings" varag'ida ko'rinadi.

SHARTNOMA (contract) bilan ishlamaydi — yaratmaydi ham, biriktirmaydi ham
(projects_call_recording'da ham yo'q). CRM moduli bilan mustaqil: birga o'rnatilsa
ikkovi ham ishlaydi; metodlar `_ct_` prefiksli — to'qnashmasin.
"""
import logging
import mimetypes

from markupsafe import Markup, escape

from odoo import _, fields, models

_logger = logging.getLogger(__name__)

try:
    import phonenumbers
except ImportError:  # phone_validation bog'liqligi buni ta'minlaydi
    phonenumbers = None


def normalize_number(raw, region):
    """Raqamni E.164'ga (`+998901112233`) keltiradi. Bo'lmasa — oxirgi 9 raqam."""
    if not raw:
        return False
    raw = str(raw).strip()
    if phonenumbers:
        try:
            num = phonenumbers.parse(raw, region or "UZ")
            if phonenumbers.is_valid_number(num):
                return phonenumbers.format_number(num, phonenumbers.PhoneNumberFormat.E164)
        except phonenumbers.NumberParseException:
            pass
    digits = "".join(c for c in raw if c.isdigit())
    return digits[-9:] if len(digits) >= 7 else False


def _fmt_duration(seconds):
    seconds = int(seconds or 0)
    return "%02d:%02d" % (seconds // 60, seconds % 60)


class LevelixCall(models.Model):
    _inherit = "levelix.calls.call"

    # CRM ham partner_id/operator_user_id ta'riflaydi — bir xil ta'rif (mustaqillik uchun).
    partner_id = fields.Many2one("res.partner", string="Contact", index=True, check_company=True)
    operator_user_id = fields.Many2one("res.users", string="Operator")

    # Kontakt chatteri holati (to'qnashuvsiz nomlar)
    partner_message_id = fields.Many2one("mail.message", string="Contact Chatter Message", copy=False)

    # ---------- Ingest hook ----------

    def ingest(self, payload, event_type, config):
        rec = super().ingest(payload, event_type, config)
        if rec:
            try:
                rec.sudo()._process_partner(event_type)
            except Exception as e:  # noqa: BLE001 — bu ishlov eventni buzmasin
                _logger.exception("Levelix contact processing failed: %s", e)
        return rec

    def _ct_chatter_lang(self):
        """Chatter body qaysi tilda render bo'ladi. Webhook ingest context'i admin/en_US
        bo'lgani uchun aniq belgilaymiz — kompaniya (partner) tili, aks holda en_US."""
        return (self.company_id.partner_id.lang
                or self.env.company.partner_id.lang
                or "en_US")

    # ---------- Kontakt ishlovi ----------

    def _ct_region(self):
        return (self.company_id.country_id.code or self.env.company.country_id.code or "UZ")

    def _ct_company_domain(self):
        """Multi-company matching domeni: shared (company_id=False) YOKI shu qo'ng'iroq
        kompaniyasi. `sudo()` record rule'larni bypass qilgani uchun ZARUR (A.7.1)."""
        cid = (self.company_id or self.env.company).id
        return ["|", ("company_id", "=", False), ("company_id", "=", cid)]

    def _process_partner(self, event_type):
        self.ensure_one()
        # Multi-company: matching/create O'Z kompaniyasi kontekstida.
        if self.company_id:
            self = self.with_company(self.company_id)
        # 1. Operator moslash — EMAIL bo'yicha (chatterda ko'rsatish uchun).
        if not self.operator_user_id and self.backend_email:
            self.operator_user_id = self._ct_match_operator(self.backend_email)
        # 2. Kontakt bog'lash (bir marta)
        if not self.partner_id:
            self._ct_link_partner()
        # 3. Chatter (kontakt bo'lsa) — kompaniya tilida render (webhook context'i en bo'lgani uchun).
        #    Har ingest'da qayta ishlaydi (kech-audio uchun) — shu bois "processed" flag YO'Q.
        if self.partner_id:
            self.with_context(lang=self._ct_chatter_lang())._ct_sync_chatter()

    def _ct_match_operator(self, email):
        """Operatorni email bo'yicha topadi: 1) Odoo user login/email (AVTO),
        2) CRM mapping jadvali (levelix.calls.user.map) — agar CRM o'rnatilgan bo'lsa."""
        if not email:
            return False
        cid = (self.company_id or self.env.company).id
        user = self.env["res.users"].search(
            [("company_ids", "in", cid),
             "|", ("login", "=ilike", email), ("email", "=ilike", email)],
            limit=1,
        )
        if user:
            return user
        if "levelix.calls.user.map" in self.env:
            m = self.env["levelix.calls.user.map"].search(
                self._ct_company_domain()
                + [("backend_email", "=ilike", email), ("user_id", "!=", False)],
                limit=1,
            )
            return m.user_id if m else False
        return False

    def _ct_link_partner(self):
        """Raqam → kontakt (projects_call_recording uslubi, sodda).

        1. Raqam bo'yicha kontaktni top; yo'q bo'lsa YARAT ("Call from <raqam>").
        2. Holding bo'lsa — holdingga yo'naltir (contact_hierarchy bo'lsa).
        """
        region = self._ct_region()
        e164 = normalize_number(self.number_e164 or self.number, region)
        if not e164:
            return

        partner = self._ct_find_partner(e164, region)
        if not partner:
            # P2.3: saqlanadigan raqam manba qiymati (number_e164/number) — lossy fallback EMAS.
            phone = self.number_e164 or self.number or e164
            partner = self.env["res.partner"].create({
                "name": self.contact_name or (_("Call %s") % phone),
                "phone": phone,
            })

        # Holding-aware: holding bo'lsa unga yo'naltir (contact_hierarchy o'rnatilgan bo'lsa)
        if "holding_id" in partner._fields and partner.holding_id:
            partner = partner.holding_id

        self.partner_id = partner or False

    def _ct_find_partner(self, e164, region):
        dom = self._ct_company_domain()
        # phone_sanitized — Odoo o'zi E.164'ga normallashtirib saqlaydi (eng ishonchli)
        p = self.env["res.partner"].search(dom + [("phone_sanitized", "=", e164)], limit=1)
        if p:
            return p
        # Fallback: xom phone bo'yicha (baza tuzatilmagan bo'lsa)
        suffix = "".join(c for c in e164 if c.isdigit())[-9:]
        if not suffix:
            return False
        for cand in self.env["res.partner"].search(dom + [("phone", "ilike", suffix)], limit=30):
            if normalize_number(cand.phone, region) == e164:
                return cand
        return False

    # ---------- Chatter (kontakt ustida) ----------

    def _ct_direction_label(self):
        return {"incoming": _("Incoming"), "outgoing": _("Outgoing")}.get(self.direction, _("Call"))

    def _ct_status_label(self):
        """Backend status kodini (answered/missed/cancelled) tarjimali label'ga o'giradi."""
        return {
            "answered": _("Answered"),
            "missed": _("Missed"),
            "cancelled": _("Cancelled"),
        }.get(self.status, self.status or "")

    def _ct_msg_subject(self):
        return "%s · %s" % (self._ct_direction_label(), self.number_e164 or self.number or "")

    def _ct_render_body(self, att=None):
        """Chatter body: asosiy info + chiziqli audio player + ochiluvchi tafsilotlar.

        Xom `str` qaytaradi — body SQL orqali yoziladi (sanitize `<audio controls>`ni
        o'chirmasin uchun), shuning uchun foydalanuvchi ma'lumotlari ESCAPE qilinadi.
        """
        def esc(v):
            return str(escape(v if v not in (None, False, "") else "—"))

        arrow = "⬇" if self.direction == "incoming" else "⬆" if self.direction == "outgoing" else "•"
        head = "%s %s · %s · %s · %s" % (
            arrow, esc(self._ct_direction_label()),
            esc(self.number_e164 or self.number), esc(self._ct_status_label()),
            _fmt_duration(self.duration),
        )
        when = esc(fields.Datetime.to_string(self.start_time)) if self.start_time else ""

        audio = ""
        if att:
            audio = ('<audio controls preload="metadata" style="width:100%%;max-width:320px;'
                     'margin:6px 0" src="/web/content/%s?download=false"></audio>') % att.id

        operator = self.operator_user_id or (
            self._ct_match_operator(self.backend_email) if self.backend_email else False
        )
        rows = [
            (_("Operator"), operator.name if operator else None),
            (_("Started"), fields.Datetime.to_string(self.start_time)),
            (_("Answered"), fields.Datetime.to_string(self.answer_time)),
            (_("Ended"), fields.Datetime.to_string(self.end_time)),
            (_("Call UID"), self.call_uid),
        ]
        details = "".join("<li><b>%s:</b> %s</li>" % (esc(k), esc(v)) for k, v in rows)

        return (
            '<div>'
            '<div style="font-size:14px"><b>%s</b></div>'
            '<div style="color:#888;font-size:12px">%s</div>'
            '%s'
            '<details style="margin-top:6px"><summary style="cursor:pointer;color:#888">%s</summary>'
            '<ul style="margin:4px 0 0 0">%s</ul></details>'
            '</div>'
        ) % (head, when, audio, esc(_("Details")), details)

    def _ct_ensure_audio_attachment(self):
        """Audio faylni KONTAKTga attachment qiladi (/web/content huquqi uchun)."""
        self.ensure_one()
        if not self.recording or not self.partner_id:
            return None
        name = self.recording_filename or ("call_%s.opus" % self.id)
        Att = self.env["ir.attachment"]
        att = Att.search([
            ("res_model", "=", "res.partner"), ("res_id", "=", self.partner_id.id),
            ("name", "=", name),
        ], limit=1)
        if att:
            return att
        mime = mimetypes.guess_type(name)[0] or "audio/ogg"
        return Att.create({
            "name": name, "datas": self.recording,
            "res_model": "res.partner", "res_id": self.partner_id.id, "mimetype": mime,
        })

    def _ct_write_body_raw(self, html):
        """Body'ni SQL orqali yozadi — ORM sanitize `<audio controls>`ni o'chiradi."""
        self.env.cr.execute(
            "UPDATE mail_message SET body = %s WHERE id = %s", (html, self.partner_message_id.id)
        )
        self.partner_message_id.invalidate_recordset(["body"])

    def _ct_sync_chatter(self):
        """Bitta message post yoki (kech audio) yangilash — body SQL orqali (player uchun)."""
        self.ensure_one()
        if not self.partner_message_id:
            msg = self.partner_id.message_post(
                subject=self._ct_msg_subject(),
                body=Markup(self._ct_render_body()),  # dastlabki (audiosiz)
                message_type="comment",
                subtype_xmlid="mail.mt_note",
            )
            self.partner_message_id = msg
        att = self._ct_ensure_audio_attachment() if self.recording else None
        self._ct_write_body_raw(self._ct_render_body(att))
