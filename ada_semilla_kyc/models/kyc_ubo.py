from odoo import models, fields, api, _
from odoo.exceptions import ValidationError

class KycUbo(models.Model):
    _name = 'kyc.ubo'
    _description = 'Ultimate Beneficial Owner'
    _order = 'name'

    kyc_id = fields.Many2one('kyc.kyc', string=_('KYC Application'), required=True, ondelete='cascade')
    name = fields.Char(string=_('Full Name'), required=True)
    email = fields.Char(string=_('Email Address'))
    ownership_percentage = fields.Float(string=_('Ownership Percentage'), required=True)

    @api.constrains('ownership_percentage')
    def _check_ownership_percentage(self):
        for record in self:
            if record.ownership_percentage <= 0 or record.ownership_percentage > 100:
                raise ValidationError(_('The ownership percentage must be between 0.01 and 100.'))