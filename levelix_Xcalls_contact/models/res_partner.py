# -*- coding: utf-8 -*-
"""Kontakt kengaytmasi — qo'ng'iroq yozuvlari varag'i (projects_call_recording uslubi).

Kontakt (res.partner) formasida "Call Recordings" varag'i: shu kontaktga tegishli
`levelix.calls.call` yozuvlari (sana, yo'nalish, raqam, davomiylik, operator, audio).
"""
from odoo import _, api, fields, models


class ResPartner(models.Model):
    _inherit = "res.partner"

    call_recording_ids = fields.One2many(
        comodel_name="levelix.calls.call",
        inverse_name="partner_id",
        string="Call Recordings",
    )
    call_recording_count = fields.Integer(
        string="Calls", compute="_compute_call_recording_count"
    )

    @api.depends("call_recording_ids")
    def _compute_call_recording_count(self):
        for rec in self:
            rec.call_recording_count = len(rec.call_recording_ids)

    def action_view_call_recordings(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Call Recordings"),
            "res_model": "levelix.calls.call",
            "view_mode": "list,form",
            "domain": [("partner_id", "=", self.id)],
        }
