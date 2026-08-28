# -*- coding: utf-8 -*-
"""Modul testlari (projects_call_recording uslubi): raqam → kontakt (yo'q bo'lsa yarat)
→ chatter (kontakt ustida) + kontaktning "Call Recordings" varag'i. SHARTNOMA YO'Q."""
import base64

from odoo.tests.common import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestContact(TransactionCase):

    def setUp(self):
        super().setUp()
        Config = self.env["levelix.calls.config"]
        self.config = Config.search([("company_id", "=", self.env.company.id)], limit=1)
        if not self.config:
            self.config = Config.create({
                "name": "Test Contact",
                "company_id": self.env.company.id,
                "webhook_secret": "secret",
                "endpoint_token": "ctok",
            })
        self.Call = self.env["levelix.calls.call"]
        self.Partner = self.env["res.partner"]
        self.op = self.env["res.users"].create({
            "name": "Operator One",
            "login": "op-contact@test.com",
            "email": "op-contact@test.com",
        })

    def _finished(self, uid, number, email=None, status="answered"):
        return {"call": {
            "uid": uid, "direction": "incoming", "number": number,
            "number_e164": number, "status": status, "duration": 12,
            "user_email": email,
        }}

    def _ingest(self, *args, **kw):
        return self.Call.ingest(self._finished(*args, **kw), "call.finished", self.config)

    def _partner_body(self, partner):
        return " ".join(partner.message_ids.mapped(lambda m: m.body or ""))

    # ---------- T1: notanish raqam → kontakt yaratiladi + bog'lanadi ----------

    def test_t1_unknown_creates_partner(self):
        rec = self._ingest("ct1", "+998911111101", email="op-contact@test.com")
        self.assertTrue(rec.partner_id, "kontakt yaratilishi kerak")
        self.assertEqual(rec.partner_id.phone, "+998911111101")

    # ---------- T2: mavjud kontakt → bog'lanadi (yangi yaratilmaydi) ----------

    def test_t2_known_partner_linked(self):
        partner = self.Partner.create({"name": "Known A", "phone": "+998911111102"})
        before = self.Partner.search_count([])
        rec = self._ingest("ct2", "+998911111102")
        self.assertEqual(rec.partner_id, partner)
        self.assertEqual(self.Partner.search_count([]), before, "yangi kontakt yaratilmasligi kerak")

    # ---------- T3: operator email = Odoo user login ----------

    def test_t3_operator_match(self):
        rec = self._ingest("ct3", "+998911111103", email="op-contact@test.com")
        self.assertEqual(rec.operator_user_id, self.op)

    # ---------- T4: chatter message (kontakt ustida) + status + operator ----------

    def test_t4_chatter_on_partner(self):
        rec = self._ingest("ct4", "+998911111104", email="op-contact@test.com", status="answered")
        self.assertTrue(rec.partner_message_id)
        self.assertEqual(rec.partner_message_id.model, "res.partner")
        self.assertEqual(rec.partner_message_id.res_id, rec.partner_id.id)
        # Chatter kompaniya tilida render bo'ladi (tarjima yoqilsa status ham tarjimalanadi),
        # shu bois tildan mustaqil belgilarni tekshiramiz: operator ismi + raqam.
        body = self._partner_body(rec.partner_id)
        self.assertIn("Operator One", body)
        self.assertIn("+998911111104", body)

    # ---------- T5: kech audio (recording.ready) → o'sha message yangilanadi ----------

    def test_t5_late_audio_attaches(self):
        rec = self._ingest("ct5", "+998911111105")
        msg = rec.partner_message_id
        self.assertTrue(msg)
        rec.recording = base64.b64encode(b"FAKEAUDIO")
        rec.recording_filename = "ct5.opus"
        rec._process_partner("recording.ready")
        self.assertEqual(rec.partner_message_id, msg, "o'sha message yangilanishi kerak")
        att = self.env["ir.attachment"].search([
            ("res_model", "=", "res.partner"),
            ("res_id", "=", rec.partner_id.id),
            ("name", "=", "ct5.opus"),
        ])
        self.assertTrue(att, "audio attachment paydo bo'lishi kerak")
        self.assertIn("<audio", rec.partner_message_id.body)

    # ---------- T6: kontaktning "Call Recordings" varag'i ----------

    def test_t6_partner_tab_lists_call(self):
        rec = self._ingest("ct6", "+998911111106")
        partner = rec.partner_id
        self.assertIn(rec, partner.call_recording_ids, "qo'ng'iroq kontakt varag'ida ko'rinishi kerak")
        self.assertEqual(partner.call_recording_count, 1)

    # ---------- T7: bir marta bog'lash (idempotent), shartnoma umuman yo'q ----------

    def test_t7_link_once_no_contract(self):
        rec = self._ingest("ct7", "+998911111107")
        partner = rec.partner_id
        self.assertTrue(partner)
        rec._process_partner("call.finished")
        self.assertEqual(rec.partner_id, partner)
        # shartnoma modeli bilan hech qanday bog'lanish maydoni yo'qligini tasdiqlash
        self.assertNotIn("contract_id", self.Call._fields, "contract_id maydoni bo'lmasligi kerak")

    # ---------- T8: multi-company kontakt matching (P0.2) ----------

    def test_t8_cross_company_partner_not_matched(self):
        company_b = self.env["res.company"].create({"name": "Contact CompB"})
        p_b = self.Partner.create({
            "name": "B contact", "phone": "+998900000011", "company_id": company_b.id})
        rec = self._ingest("ct8", "+998900000011")
        self.assertNotEqual(rec.partner_id, p_b, "boshqa kompaniya kontakti ilinmasligi kerak")

    # ---------- T9: parse bo'lmagan raqam — asl saqlanadi (P2.3) ----------

    def test_t9_unparseable_stores_original_number(self):
        raw = "+15550000"  # noto'g'ri (qisqa) → normalize lossy fallback beradi
        rec = self.Call.ingest({"call": {
            "uid": "ct9u", "direction": "incoming", "number": raw,
            "number_e164": False, "status": "answered", "duration": 5}},
            "call.finished", self.config)
        self.assertTrue(rec.partner_id, "kontakt yaratilishi kerak")
        self.assertEqual(rec.partner_id.phone, raw,
                         "asl raqam saqlanishi kerak (lossy 9-raqam EMAS)")
