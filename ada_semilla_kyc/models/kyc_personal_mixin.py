from odoo import models, fields, api, _
from odoo.exceptions import ValidationError

class KycPersonalMixin(models.AbstractModel):
    _name = 'kyc.personal.mixin'
    _description = 'Mixin for Personal Investment KYC Fields'

    # Campos para inversión personal
    identity_proof = fields.Binary(string='Comprobante de Identidad')
    identity_proof_filename = fields.Char()
    selfie_with_id = fields.Binary(string='Selfie con Documento')
    selfie_with_id_filename = fields.Char()
    address_proof = fields.Binary(string='Comprobante de Domicilio')
    address_proof_filename = fields.Char()
    wallet_address = fields.Char(string='Address Wallet')
    personal_comments = fields.Text(string='Comentarios')

    @api.constrains('wallet_address')
    def _check_wallet_unique(self):
        for record in self:
            if record.wallet_address:
                existing = self.search([
                    ('wallet_address', '=', record.wallet_address),
                    ('user_id', '=', record.user_id.id),
                    ('id', '!=', record.id)
                ])
                if existing:
                    raise ValidationError(_('La dirección de wallet ya está registrada para este usuario.'))

    @api.constrains('investment_type', 'identity_proof', 'selfie_with_id', 'address_proof', 'wallet_address', 'state')
    def _check_personal_fields(self):
        for record in self:
            if record.state == 'submitted' and record.investment_type == 'personal':
                if not record.identity_proof:
                    raise ValidationError(_('El comprobante de identidad es obligatorio para inversión personal.'))
                if not record.selfie_with_id:
                    raise ValidationError(_('El selfie con documento es obligatorio para inversión personal.'))
                if not record.address_proof:
                    raise ValidationError(_('El comprobante de domicilio es obligatorio para inversión personal.'))
                if not record.wallet_address:
                    raise ValidationError(_('La dirección wallet es obligatoria para inversión personal.'))