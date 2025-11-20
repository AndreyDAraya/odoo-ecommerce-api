from odoo import http, _
from odoo.http import request
from odoo.exceptions import ValidationError


class UserRegistrationController(http.Controller):

    @http.route('/user/register', type='http', auth='public', website=True, methods=['GET'])
    def register_form(self, **kwargs):
        """Display the user registration form"""
        return request.render('ada_user_registration.registration_form_template', {
            'error': kwargs.get('error', False),
            'success': kwargs.get('success', False)
        })

    @http.route('/user/register', type='http', auth='public', website=True, methods=['POST'], csrf=True)
    def register_submit(self, **post):
        """Handle user registration form submission"""
        try:
            # Extract and validate form data
            full_name = post.get('full_name', '').strip()
            email = post.get('email', '').strip()
            password = post.get('password', '')
            confirm_password = post.get('confirm_password', '')
            accepted_confidentiality = post.get('accepted_confidentiality') == 'on'

            # Basic validation
            if not full_name:
                return self.register_form(error=_('Le nom complet est obligatoire.'))
            if not email:
                return self.register_form(error=_('L\'e-mail est obligatoire.'))
            if not password:
                return self.register_form(error=_('Le mot de passe est obligatoire.'))
            if password != confirm_password:
                return self.register_form(error=_('Les mots de passe ne correspondent pas.'))
            if len(password) < 8:
                return self.register_form(error=_('Le mot de passe doit contenir au moins 8 caractères.'))
            if not accepted_confidentiality:
                return self.register_form(error=_('Vous devez accepter l\'accord de confidentialité.'))

            # Check if user already exists
            existing_user = request.env['res.users'].sudo().search([
                ('login', '=', email)
            ], limit=1)
            if existing_user:
                return self.register_form(error=_('L\'adresse e-mail est déjà enregistrée.'))

            # Check if registration already exists
            existing_registration = request.env['user.registration'].sudo().search([
                ('email', '=', email),
                ('state', 'not in', ['rejected'])
            ], limit=1)
            if existing_registration:
                return self.register_form(error=_('Une demande d\'inscription existe déjà avec cet e-mail.'))

            # Create the registration record
            registration_vals = {
                'full_name': full_name,
                'email': email,
                'password': password,
                'confirm_password': confirm_password,
                'accepted_confidentiality': accepted_confidentiality,
            }

            registration = request.env['user.registration'].sudo().create(registration_vals)

            try:
                # Generate verification token and send email
                registration.generate_verification_token()
                registration.send_verification_email()

                # Display success message and redirect to thank you page
                return request.redirect('/user/registration/thank-you')

            except Exception as e:
                # If email sending fails, delete registration and show error
                registration.unlink()
                return self.register_form(error=_('Erreur lors de l\'envoi de l\'e-mail de vérification : %(error)s', error=str(e)))

        except ValidationError as e:
            return self.register_form(error=str(e))
        except Exception as e:
            return self.register_form(error=_('Erreur lors du traitement de l\'inscription : %(error)s', error=str(e)))

    @http.route('/user/registration/thank-you', type='http', auth='public', website=True)
    def registration_thank_you(self):
        """Thank you page after successful registration"""
        return request.render('ada_user_registration.registration_success_template')

    @http.route('/user/registration/verify/<string:token>', type='http', auth='public', website=True)
    def verify_registration(self, token):
        """Handle email verification"""
        success, message = request.env['user.registration'].sudo().verify_registration_token(token)

        return request.render('ada_user_registration.verification_result_template', {
            'success': success,
            'message': message
        })
