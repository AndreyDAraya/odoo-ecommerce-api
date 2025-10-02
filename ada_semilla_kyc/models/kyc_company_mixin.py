from odoo import models, fields, api, _
from odoo.exceptions import ValidationError

class KycCompanyMixin(models.AbstractModel):
    _name = 'kyc.company.mixin'
    _description = 'Mixin for Company Investment KYC Fields'

    # Campos para inversión empresarial
    company_name = fields.Char(string='Nombre de la Empresa')
    company_registration = fields.Char(string='Número de Registro')
    company_position = fields.Char(string='Cargo en la Empresa')
    company_website = fields.Char(string='Sitio Web de la Empresa')
    company_address = fields.Text(string='Domicilio de la Empresa')
    company_identity_proof = fields.Binary(string='Comprobante de Identidad de la Empresa')
    company_identity_proof_filename = fields.Char()
    company_address_proof = fields.Binary(string='Comprobante de Domicilio de la Empresa')
    company_address_proof_filename = fields.Char()
    legal_existence_doc = fields.Binary(string='Documento de Existencia Legal')
    legal_existence_doc_filename = fields.Char()
    company_wallet_address = fields.Char(string='Dirección Wallet de la Empresa')
    company_comments = fields.Text(string='Comentarios de la Empresa')

    # Ultimate Beneficial Owners
    ubo_ids = fields.One2many('kyc.ubo', 'kyc_id', string='Beneficiarios Finales')

    @api.constrains('company_wallet_address')
    def _check_company_wallet_unique(self):
        for record in self:
            if record.company_wallet_address:
                existing = self.search([
                    ('company_wallet_address', '=', record.company_wallet_address),
                    ('user_id', '=', record.user_id.id),
                    ('id', '!=', record.id)
                ])
                if existing:
                    raise ValidationError(_('La dirección de wallet de la empresa ya está registrada para este usuario.'))

    @api.constrains('investment_type', 'company_name', 'company_registration', 'company_position', 'company_address', 'company_identity_proof', 'company_address_proof', 'legal_existence_doc', 'company_wallet_address', 'state')
    def _check_company_fields(self):
        for record in self:
            if record.state == 'submitted' and record.investment_type == 'company':
                if not record.company_name:
                    raise ValidationError(_('El nombre de la empresa es obligatorio para inversión empresarial.'))
                if not record.company_registration:
                    raise ValidationError(_('El número de registro es obligatorio para inversión empresarial.'))
                if not record.company_position:
                    raise ValidationError(_('El cargo en la empresa es obligatorio para inversión empresarial.'))
                if not record.company_address:
                    raise ValidationError(_('El domicilio de la empresa es obligatorio para inversión empresarial.'))
                if not record.company_identity_proof:
                    raise ValidationError(_('El comprobante de identidad es obligatorio para inversión empresarial.'))
                if not record.company_address_proof:
                    raise ValidationError(_('El comprobante de domicilio es obligatorio para inversión empresarial.'))
                if not record.legal_existence_doc:
                    raise ValidationError(_('El documento de existencia legal es obligatorio para inversión empresarial.'))
                if not record.company_wallet_address:
                    raise ValidationError(_('La dirección wallet es obligatoria para inversión empresarial.'))