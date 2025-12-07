from odoo import models, fields, api, _
from odoo.exceptions import ValidationError

class KycUbo(models.Model):
    _name = 'kyc.ubo'
    _description = 'Ultimate Beneficial Owner'
    _order = 'sequence, id'

    sequence = fields.Integer(default=10)
    kyc_id = fields.Many2one('kyc.kyc', string=_('KYC Application'), required=True, ondelete='cascade')
    name = fields.Char(string=_('Full Name'), required=True)
    email = fields.Char(string=_('Email Address'))
    ownership_percentage = fields.Float(string=_('Ownership Percentage'), required=True)

    # Company UBO support
    is_company = fields.Boolean(string=_('Is Company'), default=False)
    parent_ubo_id = fields.Many2one('kyc.ubo', string=_('Parent UBO'), ondelete='cascade')
    child_ubo_ids = fields.One2many('kyc.ubo', 'parent_ubo_id', string=_('Beneficiaries'))

    @api.constrains('ownership_percentage')
    def _check_ownership_percentage(self):
        for record in self:
            if record.ownership_percentage <= 0 or record.ownership_percentage > 100:
                raise ValidationError(_('The ownership percentage must be between 0.01 and 100.'))

    @api.constrains('is_company', 'child_ubo_ids')
    def _check_company_ubo(self):
        for record in self:
            if record.is_company and not record.child_ubo_ids:
                raise ValidationError(_('A Company UBO must have at least one beneficiary (UBO).'))