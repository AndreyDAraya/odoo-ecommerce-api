from odoo import models, fields, api, _
from odoo.exceptions import ValidationError


class KycValidator(models.Model):
    _name = 'kyc.validator'
    _description = 'KYC Validator Contact'
    _order = 'partner_name'

    partner_id = fields.Many2one('res.partner', string=_('Contact'), required=True, help=_('Associated contact'))
    active = fields.Boolean(default=True, string=_('Active'))

    # Computed fields from partner
    partner_name = fields.Char(compute='_compute_partner_name', store=True)
    partner_email = fields.Char(compute='_compute_partner_email', store=False)

    @api.depends('partner_id.name')
    def _compute_partner_name(self):
        for record in self:
            if record.partner_id:
                record.partner_name = record.partner_id.name
            else:
                record.partner_name = False

    @api.depends('partner_id.email')
    def _compute_partner_email(self):
        for record in self:
            if record.partner_id:
                record.partner_email = record.partner_id.email
            else:
                record.partner_email = False

    class Constraint:
        _unique = [
            ['partner_id', "Partner must be unique!"],
        ]

    @api.constrains('partner_id')
    def _check_partner_id(self):
        for record in self:
            if record.partner_id and not record.partner_id.email:
                raise ValidationError(_('The contact must have an email address.'))
