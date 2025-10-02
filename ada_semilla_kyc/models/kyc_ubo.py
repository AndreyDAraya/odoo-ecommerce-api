from odoo import models, fields, api, _
from odoo.exceptions import ValidationError

class KycUbo(models.Model):
    _name = 'kyc.ubo'
    _description = 'Ultimate Beneficial Owner'
    _order = 'name'

    kyc_id = fields.Many2one('kyc.kyc', string='KYC Application', required=True, ondelete='cascade')
    name = fields.Char(string='Nombre Completo', required=True)
    email = fields.Char(string='Correo Electrónico')
    ownership_percentage = fields.Float(string='Porcentaje de Propiedad', required=True)

    @api.constrains('ownership_percentage')
    def _check_ownership_percentage(self):
        for record in self:
            if record.ownership_percentage <= 0 or record.ownership_percentage > 100:
                raise ValidationError(_('El porcentaje de propiedad debe estar entre 0.01 y 100.'))