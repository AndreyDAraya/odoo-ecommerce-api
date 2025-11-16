from odoo import models, fields, api, _
from odoo.exceptions import ValidationError
from datetime import timedelta
from odoo import fields as odoo_fields
import hashlib
import uuid


class UserRegistration(models.Model):
    _name = 'user.registration'
    _description = 'User Registration'
    _rec_name = 'full_name'

    full_name = fields.Char(string='Full Name', required=True)
    email = fields.Char(string='Email', required=True)
    password = fields.Char(string='Password', required=True)
    confirm_password = fields.Char(string='Confirm Password', required=True)
    accepted_confidentiality = fields.Boolean(
        string='I accept the Confidentiality Agreement',
        required=True
    )
    registration_date = fields.Datetime(
        string='Registration Date',
        default=lambda self: fields.Datetime.now()
    )
    verification_token = fields.Char(
        string='Verification Token',
        copy=False,
        readonly=True
    )
    token_expiry = fields.Datetime(
        string='Token Expiry',
        copy=False
    )
    verification_url_computed = fields.Char(
        string='Verification URL',
        compute='_compute_verification_url',
        readonly=True
    )
    state = fields.Selection([
        ('draft', 'Draft'),
        ('confirmed', 'Confirmed'),
        ('active', 'Active'),
        ('rejected', 'Rejected')
    ], default='draft', string='Status')
    
    def _compute_verification_url(self):
        """Compute the verification URL for email template"""
        base_url = self.env['ir.config_parameter'].sudo().get_param('web.base.url')
        for record in self:
            if record.verification_token:
                record.verification_url_computed = f"{base_url}/user/registration/verify/{record.verification_token}"
            else:
                record.verification_url_computed = False
    
    verification_url_computed = fields.Char(
        string='Verification URL',
        compute='_compute_verification_url',
        store=False
    )

    @api.constrains('email')
    def _check_email_unique(self):
        for record in self:
            if record.email:
                # Check if email already exists in res.users
                existing_user = self.env['res.users'].sudo().search([
                    ('login', '=', record.email)
                ], limit=1)
                if existing_user:
                    raise ValidationError(_('Email address is already registered.'))

                # Check if email already exists in other registrations
                existing_registration = self.env['user.registration'].search([
                    ('email', '=', record.email),
                    ('id', '!=', record.id),
                    ('state', 'not in', ['rejected'])
                ], limit=1)
                if existing_registration:
                    raise ValidationError(_('This email is already being used for registration.'))

    @api.constrains('password', 'confirm_password')
    def _check_passwords(self):
        for record in self:
            if record.password and record.confirm_password:
                if record.password != record.confirm_password:
                    raise ValidationError(_('Passwords do not match.'))
                if len(record.password) < 8:
                    raise ValidationError(_('Password must be at least 8 characters long.'))

    @api.constrains('accepted_confidentiality')
    def _check_confidentiality(self):
        for record in self:
            if not record.accepted_confidentiality:
                raise ValidationError(_('You must accept the confidentiality agreement to register.'))

    def action_confirm_registration(self):
        """Confirm the registration and create the Portal user after email verification"""
        self.ensure_one()
        if self.state != 'draft':
            raise ValidationError(_('Registration is not in draft state.'))

        try:
            # Create partner first
            partner = self.env['res.partner'].sudo().create({
                'name': self.full_name,
                'email': self.email,
            })

            # Create INACTIVE user - cannot login until email is verified
            user_vals = {
                'partner_id': partner.id,
                'login': self.email,
                'password': self.password,
                'active': False,  # IMPORTANT: User is inactive until email verification
            }

            new_user = self.env['res.users'].sudo().with_context(
                no_reset_password=True
            ).create(user_vals)
            
            # Assign portal group using direct SQL execution
            portal_group_id = self.env.ref('base.group_portal').id
            
            # Use direct SQL to set groups
            self.env.cr.execute("""
                DELETE FROM res_groups_users_rel
                WHERE uid = %s
            """, (new_user.id,))
            
            self.env.cr.execute("""
                INSERT INTO res_groups_users_rel (gid, uid)
                VALUES (%s, %s)
            """, (portal_group_id, new_user.id))
            
            # Update registration state to confirmed (waiting for email verification)
            self.write({
                'state': 'confirmed'
            })
            
            return new_user

        except Exception as e:
            # If user creation fails, mark registration as rejected
            self.write({'state': 'rejected'})
            raise ValidationError(_('Failed to create user account: %s') % str(e))

    def action_reject_registration(self):
        """Reject the registration"""
        self.ensure_one()
        self.write({'state': 'rejected'})

    def get_registration_form_data(self):
        """Return data for the registration form"""
        return {
            'full_name': '',
            'email': '',
            'accepted_confidentiality': False,
        }

    def generate_verification_token(self):
        """Generate a unique verification token"""
        self.ensure_one()
        token = str(uuid.uuid4())
        expiry = odoo_fields.Datetime.now() + timedelta(hours=24)  # Token expires in 24 hours
        self.write({
            'verification_token': token,
            'token_expiry': expiry,
        })
        return token

    def send_verification_email(self):
        """Send verification email immediately"""
        self.ensure_one()
        if not self.verification_token:
            self.generate_verification_token()

        # Get email template
        template = self.env.ref('ada_user_registration.registration_verification_email_template', raise_if_not_found=False)
        if template:
            # Send email immediately - force send
            template.sudo().send_mail(
                self.id,
                force_send=True,
                email_values={
                    'email_to': self.email,
                }
            )

    @api.model
    def verify_registration_token(self, token):
        """Verify the registration token and activate the Portal user account"""
        registration = self.search([
            ('verification_token', '=', token),
            ('state', 'in', ['draft', 'confirmed']),  # Allow verification for both states
        ], limit=1)

        if not registration:
            return False, "Token de verificación inválido o ya utilizado."

        # Check if token has expired
        if registration.token_expiry and odoo_fields.Datetime.now() > registration.token_expiry:
            return False, "El token de verificación ha expirado. Por favor solicita un nuevo enlace de verificación."

        try:
            # If user doesn't exist yet, create it
            user = self.env['res.users'].sudo().search([
                ('login', '=', registration.email)
            ], limit=1)
            
            if not user:
                # Create the user account (inactive initially)
                user = registration.action_confirm_registration()
            
            # ACTIVATE the user account - now they can login
            user.sudo().write({'active': True})

            # Update registration to active state
            registration.write({
                'state': 'active',
                'verification_token': False,
                'token_expiry': False,
            })

            return True, f"¡Cuenta verificada exitosamente! Ya puedes iniciar sesión con tu correo electrónico. Bienvenido, {user.name}."
        except Exception as e:
            registration.write({'state': 'rejected'})
            return False, f"Error al verificar la cuenta: {str(e)}"
