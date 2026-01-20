# -*- coding: utf-8 -*-
from odoo import fields, models


class ResUsers(models.Model):
    _inherit = 'res.users'

    access_token = fields.Char(string='Mobile Access Token', index=True)
