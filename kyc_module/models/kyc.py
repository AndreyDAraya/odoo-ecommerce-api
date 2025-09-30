from odoo import models, fields, api, _
from odoo.exceptions import ValidationError

class KycRejectionWizard(models.TransientModel):
    _name = 'kyc.rejection.wizard'
    _description = 'Wizard para Motivo de Rechazo KYC'

    rejection_reason = fields.Text(string='Motivo del Rechazo', required=True)
    kyc_id = fields.Many2one('kyc.kyc', string='Solicitud KYC')

    def action_confirm_rejection(self):
        self.ensure_one()
        if self.kyc_id:
            self.kyc_id.action_reject(self.rejection_reason)
        return {'type': 'ir.actions.act_window_close'}

class Kyc(models.Model):
    _name = 'kyc.kyc'
    _description = 'KYC Application'
    _order = 'submission_date desc'

    # Campos comunes
    name = fields.Char(string='Nombre Completo')
    birth_date = fields.Date(string='Fecha de Nacimiento')
    marital_status = fields.Selection([
        ('single', 'Soltero'),
        ('married', 'Casado'),
        ('divorced', 'Divorciado'),
        ('widowed', 'Viudo')
    ], string='Estado Civil')
    profession = fields.Char(string='Profesión')
    phone = fields.Char(string='Número de Teléfono')
    email = fields.Char(string='Correo Electrónico')
    id_type = fields.Selection([
        ('cedula', 'Cédula'),
        ('pasaporte', 'Pasaporte')
    ], string='Tipo de Identificación')
    id_number = fields.Char(string='Número de Identificación')
    address = fields.Text(string='Domicilio')

    # Tipo de inversión
    investment_type = fields.Selection([
        ('personal', 'Personal'),
        ('company', 'Empresa')
    ], string='Tipo de Inversión')

    # Campos para inversión personal
    identity_proof = fields.Binary(string='Comprobante de Identidad')
    identity_proof_filename = fields.Char()
    selfie_with_id = fields.Binary(string='Selfie con Documento')
    selfie_with_id_filename = fields.Char()
    address_proof = fields.Binary(string='Comprobante de Domicilio')
    address_proof_filename = fields.Char()
    wallet_address = fields.Char(string='Address Wallet')
    personal_comments = fields.Text(string='Comentarios')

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

    # Aceptaciones Legales
    accepted_semilla_commitment = fields.Boolean(
        string='Acepto los Valores, Cualidades y Compromiso de Semilla',
        help='Aceptación electrónica de los términos de Semilla',
        default=False
    )
    accepted_confidentiality = fields.Boolean(
        string='Acepto el Acuerdo de Confidencialidad',
        help='Aceptación del acuerdo de no divulgación',
        default=False
    )

    # Estado y metadatos
    state = fields.Selection([
        ('draft', 'Borrador'),
        ('submitted', 'Enviado'),
        ('approved', 'Aprobado'),
        ('rejected', 'Rechazado')
    ], string='Estado', default='draft')
    rejection_reason = fields.Text(string='Motivo del Rechazo', readonly=True)
    user_id = fields.Many2one('res.users', string='Usuario', default=lambda self: self.env.user)
    submission_date = fields.Datetime(string='Fecha de Envío', readonly=True)

    @api.constrains('email')
    def _check_email(self):
        for record in self:
            if record.email and '@' not in record.email:
                raise ValidationError(_('El correo electrónico debe tener un formato válido.'))

    @api.constrains('phone')
    def _check_phone(self):
        for record in self:
            if record.phone and (len(record.phone) < 6 or len(record.phone) > 14):
                raise ValidationError(_('El número de teléfono debe tener entre 6 y 14 dígitos.'))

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


    @api.model
    def create(self, vals):
        record = super(Kyc, self).create(vals)
        if record.state == 'submitted':
            record.submission_date = fields.Datetime.now()
        return record

    def write(self, vals):
        if vals.get('state') == 'submitted':
            vals['submission_date'] = fields.Datetime.now()
        return super(Kyc, self).write(vals)

    def action_submit(self):
        self.ensure_one()
        self.write({'state': 'submitted'})

    def action_approve(self):
        self.ensure_one()
        self.write({'state': 'approved'})

    def action_reject(self, reason=None):
        self.ensure_one()
        if reason:
            self.write({
                'state': 'rejected',
                'rejection_reason': reason
            })
        else:
            # Abrir wizard para ingresar motivo
            return {
                'name': 'Motivo del Rechazo',
                'type': 'ir.actions.act_window',
                'res_model': 'kyc.rejection.wizard',
                'view_mode': 'form',
                'target': 'new',
                'context': {'default_kyc_id': self.id}
            }