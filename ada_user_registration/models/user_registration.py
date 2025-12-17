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

    full_name = fields.Char(string=_('Nom complet'), required=True)
    email = fields.Char(string=_('Adresse e-mail'), required=True)
    password = fields.Char(string=_('Mot de passe'), required=True)
    confirm_password = fields.Char(string=_('Confirmer le mot de passe'), required=True)
    accepted_confidentiality = fields.Boolean(
        string=_("J'accepte l'Accord de confidentialité"),
        required=True
    )
    registration_date = fields.Datetime(
        string=_("Date d'inscription"),
        default=lambda self: fields.Datetime.now()
    )
    verification_token = fields.Char(
        string=_('Jeton de vérification'),
        copy=False,
        readonly=True
    )
    token_expiry = fields.Datetime(
        string=_('Expiration du jeton'),
        copy=False
    )

    state = fields.Selection([
        ('draft', _('Brouillon')),
        ('confirmed', _('Confirmé')),
        ('active', _('Actif')),
        ('rejected', _('Rejeté'))
    ], default='draft', string=_('Statut'))
    
    def _compute_verification_url(self):
        """Compute the verification URL for email template"""
        base_url = self.env['ir.config_parameter'].sudo().get_param('web.base.url')
        for record in self:
            if record.verification_token:
                record.verification_url_computed = f"{base_url}/user/registration/verify/{record.verification_token}"
            else:
                record.verification_url_computed = False
    
    verification_url_computed = fields.Char(
        string='URL de vérification',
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
                    raise ValidationError(_('L\'adresse e-mail est déjà enregistrée.'))

                # Check if email already exists in other registrations
                existing_registration = self.env['user.registration'].search([
                    ('email', '=', record.email),
                    ('id', '!=', record.id),
                    ('state', 'not in', ['rejected'])
                ], limit=1)
                if existing_registration:
                    raise ValidationError(_('Cet email est déjà utilisé pour l\'inscription.'))

    @api.constrains('password', 'confirm_password')
    def _check_passwords(self):
        for record in self:
            if record.password and record.confirm_password:
                if record.password != record.confirm_password:
                    raise ValidationError(_('Les mots de passe ne correspondent pas.'))
                if len(record.password) < 8:
                    raise ValidationError(_('Le mot de passe doit contenir au moins 8 caractères.'))

    @api.constrains('accepted_confidentiality')
    def _check_confidentiality(self):
        for record in self:
            if not record.accepted_confidentiality:
                raise ValidationError(_('Vous devez accepter l\'accord de confidentialité pour vous inscrire.'))

    def _create_portal_user(self):
        self.ensure_one()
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
        
        return new_user

    def action_confirm_registration(self):
        """Confirm the registration and create the Portal user after email verification"""
        self.ensure_one()
        if self.state != 'draft':
            raise ValidationError(_('L\'inscription n\'est pas en état brouillon.'))

        try:
            new_user = self._create_portal_user()
            
            # Update registration state to confirmed (waiting for email verification)
            self.write({
                'state': 'confirmed'
            })
            
            return new_user

        except Exception as e:
            # If user creation fails, mark registration as rejected
            self.write({'state': 'rejected'})
            raise ValidationError(_('Échec de la création du compte utilisateur : %s') % str(e))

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

    def action_resend_email(self):
        """Resend verification email"""
        self.ensure_one()
        # Always regenerate token to ensure it's fresh and not expired
        self.generate_verification_token()
        self.send_verification_email()
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': _('E-mail envoyé'),
                'message': _('L\'e-mail de vérification a été renvoyé avec succès.'),
                'type': 'success',
                'sticky': False,
            }
        }

    def action_manual_activate(self):
        """Manually verify and activate the user"""
        self.ensure_one()
        
        # Check if user already exists
        user = self.env['res.users'].sudo().with_context(active_test=False).search([
            ('login', '=', self.email)
        ], limit=1)
        
        if not user:
            # Create the user account (inactive initially)
            try:
                user = self._create_portal_user()
            except Exception as e:
                raise ValidationError(_('Erreur lors de la création de l\'utilisateur : %s') % str(e))
            
        # ACTIVATE the user account
        user.sudo().write({'active': True})

        # Update registration to active state
        self.write({
            'state': 'active',
            'verification_token': False,
            'token_expiry': False,
        })
        
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': _('Utilisateur activé'),
                'message': _('L\'utilisateur a été activé manuellement avec succès.'),
                'type': 'success',
                'sticky': False,
            }
        }

    @api.model
    def verify_registration_token(self, token):
        """Verify the registration token and activate the Portal user account"""
        registration = self.search([
            ('verification_token', '=', token),
            ('state', 'in', ['draft', 'confirmed']),  # Allow verification for both states
        ], limit=1)

        if not registration:
            return False, _("Jeton de vérification invalide ou déjà utilisé.")

        # Check if token has expired
        if registration.token_expiry and odoo_fields.Datetime.now() > registration.token_expiry:
            return False, _("Le jeton de vérification a expiré. Veuillez demander un nouveau lien de vérification.")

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

            return True, _("Compte vérifié avec succès ! Vous pouvez maintenant vous connecter avec votre e-mail. Bienvenue, %(name)s.", name=user.name)
        except Exception as e:
            registration.write({'state': 'rejected'})
            return False, _("Erreur de vérification du compte : %(error)s", error=str(e))
