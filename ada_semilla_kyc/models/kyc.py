from odoo import models, fields, api, _
import logging
from odoo.exceptions import ValidationError
from .constants import MARITAL_STATUS_SELECTION, ID_TYPE_SELECTION, INVESTMENT_TYPE_SELECTION, STATE_SELECTION

_logger = logging.getLogger(__name__)

class Kyc(models.Model):
    _name = 'kyc.kyc'
    _description = 'KYC Application'
    _order = 'submission_date desc'
    _inherit = ['kyc.personal.mixin', 'kyc.company.mixin', 'mail.thread']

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

        # Create activity messages for state changes
        for record in self:
            new_state = vals.get('state')
            if new_state and new_state != old_states.get(record.id):
                record._create_state_change_activity(new_state)
                record._send_state_change_email(new_state)

        return result

    def _create_state_change_activity(self, new_state):
        """Create activity message for state change"""
        self.ensure_one()

        state_messages = {
            'submitted': 'KYC application submitted for review',
            'approved': 'KYC application approved',
            'rejected': 'KYC application rejected'
        }

        message = state_messages.get(new_state, f'KYC state changed to {new_state}')
        self.message_post(body=message, subtype_xmlid='mail.mt_note')

    def _send_state_change_email(self, new_state):
        """Send email notification when KYC state changes"""
        self.ensure_one()
        _logger.info(f"KYC Debug: Sending email for state change to '{new_state}' for record {self.id}")

        template_mapping = {
            'submitted': 'ada_semilla_kyc.mail_template_kyc_submitted',
            'approved': 'ada_semilla_kyc.mail_template_kyc_approved',
            'rejected': 'ada_semilla_kyc.mail_template_kyc_rejected',
        }

        template_ref = template_mapping.get(new_state)
        _logger.info(f"KYC Debug: Template reference for '{new_state}' is '{template_ref}'")

        if template_ref:
            # Use sudo() to bypass access restrictions for email sending
            template = self.env.ref(template_ref, raise_if_not_found=False)
            if template:
                _logger.info(f"KYC Debug: Template found for '{template_ref}', proceeding to send email")
                # Set language context from user if available
                lang = self.user_id.lang if self.user_id and self.user_id.lang else self.env.lang

                try:
                    # Send to user (use email_from from template, no override)
                    result = template.sudo().with_context(lang=lang).send_mail(
                        self.id,
                        force_send=True
                    )
                    _logger.info(f"KYC Debug: Email sent successfully, result: {result}")
                    # Log email sending activity
                    self.message_post(body=f"Email notification sent for {new_state} state",
                                    subtype_xmlid='mail.mt_note')
                except Exception as e:
                    _logger.error(f"KYC Debug: Error sending email: {e}")
                    # Log email sending failure
                    self.message_post(body=f"Failed to send email notification for {new_state} state: {str(e)}",
                                    subtype_xmlid='mail.mt_note')

            else:
                _logger.error(f"KYC Debug: Template '{template_ref}' not found")
                self.message_post(body=f"Email template not found for {new_state} state",
                                subtype_xmlid='mail.mt_note')
        else:
            _logger.warning(f"KYC Debug: No template mapping found for state '{new_state}'")

        # Validator notifications removed - manual review process only

    def action_submit(self):
        self.ensure_one()
        self.write({'state': 'submitted'})

    def action_approve(self):
        self.ensure_one()
        self.write({'state': 'approved'})

    def action_reject(self, reason=None):
        self.ensure_one()
        _logger.info(f"KYC Debug: action_reject called for record {self.id} with reason: {reason}")
        if reason:
            _logger.info(f"KYC Debug: Executing rejection with reason, calling write()")
            self.write({
                'state': 'rejected',
                'rejection_reason': reason
            })
        else:
            _logger.info(f"KYC Debug: No reason provided, opening rejection wizard")
            # Abrir wizard para ingresar motivo
            return {
                'name': _('Rejection Reason'),
                'type': 'ir.actions.act_window',
                'res_model': 'kyc.rejection.wizard',
                'view_mode': 'form',
                'target': 'new',
                'context': {'default_kyc_id': self.id}
            }
