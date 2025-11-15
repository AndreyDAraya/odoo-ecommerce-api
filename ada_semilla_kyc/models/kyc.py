from odoo import models, fields, api, _
from odoo.exceptions import ValidationError
from .constants import MARITAL_STATUS_SELECTION, ID_TYPE_SELECTION, INVESTMENT_TYPE_SELECTION, STATE_SELECTION

class Kyc(models.Model):
    _name = 'kyc.kyc'
    _description = 'KYC Application'
    _order = 'submission_date desc'
    _inherit = ['kyc.personal.mixin', 'kyc.company.mixin']

    # Common fields
    name = fields.Char(string=_('Full Name'))
    birth_date = fields.Date(string=_('Birth Date'))
    marital_status = fields.Selection(MARITAL_STATUS_SELECTION, string=_('Marital Status'))
    profession = fields.Char(string=_('Profession'))
    phone = fields.Char(string=_('Phone Number'))
    email = fields.Char(string=_('Email Address'))
    id_type = fields.Selection(ID_TYPE_SELECTION, string=_('ID Type'))
    id_number = fields.Char(string=_('ID Number'))
    address = fields.Text(string=_('Address'))

    # Investment type
    investment_type = fields.Selection(INVESTMENT_TYPE_SELECTION, string=_('Investment Type'))

    # Legal acceptances
    accepted_semilla_commitment = fields.Boolean(
        string=_('I accept SEMILLA Values, Qualities and Commitment'),
        help=_('Electronic acceptance of SEMILLA terms'),
        default=False
    )
    accepted_confidentiality = fields.Boolean(
        string=_('I accept the Confidentiality Agreement'),
        help=_('Acceptance of the non-disclosure agreement'),
        default=False
    )

    # State and metadata
    state = fields.Selection(STATE_SELECTION, string=_('State'), default='draft')
    rejection_reason = fields.Text(string=_('Rejection Reason'), readonly=True)
    user_id = fields.Many2one('res.users', string=_('User'), default=lambda self: self.env.user)
    submission_date = fields.Datetime(string=_('Submission Date'), readonly=True)

    @api.constrains('email')
    def _check_email(self):
        for record in self:
            if record.email and '@' not in record.email:
                raise ValidationError(_('The email must have a valid format.'))

    @api.constrains('phone')
    def _check_phone(self):
        for record in self:
            if record.phone and (len(record.phone) < 6 or len(record.phone) > 14):
                raise ValidationError(_('The phone number must have between 6 and 14 digits.'))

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

                # Send to user
                template.sudo().with_context(lang=lang).send_mail(
                    self.id,
                    force_send=True,
                    email_values=email_values
                )

        # If submitted, send notification to validators
        if new_state == 'submitted':
            validators = self.env['kyc.validator'].search([('active', '=', True)])
            if validators:
                for validator in validators:
                    # Send email to each validator
                    self._send_notification_to_validator(validator)

    def _send_notification_to_validator(self, validator):
        """Send notification email to a specific validator"""
        self.ensure_one()

        # You can create a specific template or use mail.mail directly
        # For simplicity, send a direct email

        subject = f"KYC Application Submitted - {self.name}"
        body = f"""
        Dear {validator.name},

        A new KYC application has been submitted by {self.name} ({self.user_id.name if self.user_id else 'Unknown User'}).

        Application details:
        - Name: {self.name}
        - Email: {self.email}
        - Investment Type: {self.investment_type}
        - Submitted Date: {self.submission_date}

        Please review the application in the KYC system.

        Best regards,
        The KYC System
        """

        mail_values = {
            'subject': subject,
            'body_html': body,
            'email_to': validator.email,
            'email_from': 'system@semilla.com',  # Configure as needed
        }

        mail = self.env['mail.mail'].sudo().create(mail_values)
        mail.send()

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
                'name': _('Rejection Reason'),
                'type': 'ir.actions.act_window',
                'res_model': 'kyc.rejection.wizard',
                'view_mode': 'form',
                'target': 'new',
                'context': {'default_kyc_id': self.id}
            }
