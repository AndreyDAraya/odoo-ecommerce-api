from odoo import models, fields, api, _
from odoo.exceptions import ValidationError
from .constants import MARITAL_STATUS_SELECTION, ID_TYPE_SELECTION, INVESTMENT_TYPE_SELECTION, STATE_SELECTION

class Kyc(models.Model):
    _name = 'kyc.kyc'
    _description = 'KYC Application'
    _order = 'submission_date desc'
    _inherit = ['kyc.personal.mixin', 'kyc.company.mixin']

    # Campos comunes
    name = fields.Char(string='Nombre Completo')
    birth_date = fields.Date(string='Fecha de Nacimiento')
    marital_status = fields.Selection(MARITAL_STATUS_SELECTION, string='Estado Civil')
    profession = fields.Char(string='Profesión')
    phone = fields.Char(string='Número de Teléfono')
    email = fields.Char(string='Correo Electrónico')
    id_type = fields.Selection(ID_TYPE_SELECTION, string='Tipo de Identificación')
    id_number = fields.Char(string='Número de Identificación')
    address = fields.Text(string='Domicilio')

    # Tipo de inversión
    investment_type = fields.Selection(INVESTMENT_TYPE_SELECTION, string='Tipo de Inversión')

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
    state = fields.Selection(STATE_SELECTION, string='Estado', default='draft')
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

    @api.model
    def create(self, vals):
        record = super(Kyc, self).create(vals)
        if record.state == 'submitted':
            record.submission_date = fields.Datetime.now()
        return record

    def write(self, vals):
        # Store old state for comparison
        old_states = {record.id: record.state for record in self}

        if vals.get('state') == 'submitted':
            vals['submission_date'] = fields.Datetime.now()

        result = super(Kyc, self).write(vals)

        # Send email notifications for state changes
        for record in self:
            new_state = vals.get('state')
            if new_state and new_state != old_states.get(record.id):
                record._send_state_change_email(new_state)

        return result

    def _send_state_change_email(self, new_state):
        """Send email notification when KYC state changes"""
        self.ensure_one()
        template_mapping = {
            'submitted': 'ada_semilla_kyc.mail_template_kyc_submitted',
            'approved': 'ada_semilla_kyc.mail_template_kyc_approved',
            'rejected': 'ada_semilla_kyc.mail_template_kyc_rejected',
        }

        template_ref = template_mapping.get(new_state)
        if template_ref:
            # Use sudo() to bypass access restrictions for email sending
            template = self.env.ref(template_ref, raise_if_not_found=False)
            if template:
                # Set language context from user if available
                lang = self.user_id.lang if self.user_id and self.user_id.lang else self.env.lang

                # Optionally override email_from if user has an email
                email_values = {}
                if self.user_id and self.user_id.email:
                    email_values['email_from'] = self.user_id.email

                # Use sudo() to send email with admin privileges
                template.sudo().with_context(lang=lang).send_mail(
                    self.id,
                    force_send=True,
                    email_values=email_values
                )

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