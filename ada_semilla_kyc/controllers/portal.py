from odoo import http
from odoo.http import request
from odoo.exceptions import ValidationError
from odoo.addons.portal.controllers.portal import CustomerPortal
import base64

class KycCustomerPortal(CustomerPortal):
    
    def _prepare_home_portal_values(self, counters):
        """
        Prepara los valores para la página principal del portal, incluyendo el contador de KYC.

        Este método extiende la funcionalidad del portal base para agregar el contador
        de solicitudes KYC del usuario actual cuando se solicita en los contadores.

        Args:
            counters (list): Lista de contadores solicitados para mostrar en el portal.

        Returns:
            dict: Diccionario con los valores preparados para el template del portal,
                  incluyendo el contador 'kyc_count' si fue solicitado.

        Nota:
            El contador 'kyc_count' representa el número total de registros KYC
            asociados al usuario actual, independientemente de su estado.
        """
        values = super()._prepare_home_portal_values(counters)
        if 'kyc_count' in counters:
            kyc_count = request.env['kyc.kyc'].search_count([('user_id', '=', request.env.uid)])
            values['kyc_count'] = kyc_count
        return values

class KycPortal(http.Controller):

    @http.route('/my/kyc', type='http', auth='user', website=True)
    def kyc_form(self, **kwargs):
        kyc_record = request.env['kyc.kyc'].search([('user_id', '=', request.env.uid)], limit=1)
        if not kyc_record:
            kyc_record = request.env['kyc.kyc'].create({'user_id': request.env.uid})
        state = kyc_record.state
        if state == 'draft':
            template = 'ada_semilla_kyc.kyc_form_template'
        else:
            template = 'ada_semilla_kyc.kyc_state_template'
        return request.render(template, {
            'kyc_record': kyc_record,
            'state': state
        })

    @http.route('/my/kyc/submit', type='http', auth='user', website=True, methods=['POST'], csrf=False)
    def submit_kyc(self, **post):
        kyc_record = request.env['kyc.kyc'].search([('user_id', '=', request.env.uid)], limit=1)
        if not kyc_record:
            kyc_record = request.env['kyc.kyc'].create({'user_id': request.env.uid})

        # Validar que el estado permita envío
        if kyc_record.state != 'draft':
            raise ValidationError('No se puede enviar la solicitud en este estado. El formulario debe estar en modo borrador.')

        # Validar que investment_type esté seleccionado (usar DB ya que se guarda en paso anterior)
        investment_type = kyc_record.investment_type
        if not investment_type or investment_type not in ['personal', 'company']:
            raise ValidationError('Debe seleccionar un tipo de inversión válido.')

        # Validar campos comunes obligatorios (usar DB)
        if not kyc_record.name:
            raise ValidationError('El nombre completo es obligatorio.')
        if not kyc_record.email:
            raise ValidationError('El correo electrónico es obligatorio.')

        # Campos específicos desde post
        if investment_type == 'personal':
            # Validar campos obligatorios para personal (solo si no existen en DB)
            if not post.get('wallet_address') and not kyc_record.wallet_address:
                raise ValidationError('La dirección wallet es obligatoria para inversión personal.')
            if not post.get('identity_proof') and not kyc_record.identity_proof:
                raise ValidationError('El comprobante de identidad es obligatorio para inversión personal.')
            if not post.get('selfie_with_id') and not kyc_record.selfie_with_id:
                raise ValidationError('El selfie con documento es obligatorio para inversión personal.')
            if not post.get('address_proof') and not kyc_record.address_proof:
                raise ValidationError('El comprobante de domicilio es obligatorio para inversión personal.')

            personal_fields = {
                'wallet_address': post.get('wallet_address') or kyc_record.wallet_address,
                'personal_comments': post.get('personal_comments') or kyc_record.personal_comments,
            }
            # Procesar archivos si fueron proporcionados
            if post.get('selfie_with_id'):
                processed = self._process_file(post.get('selfie_with_id'))
                personal_fields['selfie_with_id'] = processed['data']
                personal_fields['selfie_with_id_filename'] = processed['filename']
            if post.get('identity_proof'):
                processed = self._process_file(post.get('identity_proof'))
                personal_fields['identity_proof'] = processed['data']
                personal_fields['identity_proof_filename'] = processed['filename']
            if post.get('address_proof'):
                processed = self._process_file(post.get('address_proof'))
                personal_fields['address_proof'] = processed['data']
                personal_fields['address_proof_filename'] = processed['filename']
            kyc_record.write(personal_fields)

        elif investment_type == 'company':
            # Validar campos obligatorios para company (solo si no existen en DB)
            if not post.get('company_name') and not kyc_record.company_name:
                raise ValidationError('El nombre de la empresa es obligatorio para inversión empresarial.')
            if not post.get('company_registration') and not kyc_record.company_registration:
                raise ValidationError('El número de registro es obligatorio para inversión empresarial.')
            if not post.get('company_position') and not kyc_record.company_position:
                raise ValidationError('El cargo en la empresa es obligatorio para inversión empresarial.')
            if not post.get('company_address') and not kyc_record.company_address:
                raise ValidationError('El domicilio de la empresa es obligatorio para inversión empresarial.')
            if not post.get('company_identity_proof') and not kyc_record.company_identity_proof:
                raise ValidationError('El comprobante de identidad es obligatorio para inversión empresarial.')
            if not post.get('company_address_proof') and not kyc_record.company_address_proof:
                raise ValidationError('El comprobante de domicilio es obligatorio para inversión empresarial.')
            if not post.get('legal_existence_doc') and not kyc_record.legal_existence_doc:
                raise ValidationError('El documento de existencia legal es obligatorio para inversión empresarial.')
            if not post.get('company_wallet_address') and not kyc_record.company_wallet_address:
                raise ValidationError('La dirección wallet es obligatoria para inversión empresarial.')

            company_fields = {
                'company_name': post.get('company_name') or kyc_record.company_name,
                'company_registration': post.get('company_registration') or kyc_record.company_registration,
                'company_position': post.get('company_position') or kyc_record.company_position,
                'company_website': post.get('company_website') or kyc_record.company_website,
                'company_address': post.get('company_address') or kyc_record.company_address,
                'company_wallet_address': post.get('company_wallet_address') or kyc_record.company_wallet_address,
                'company_comments': post.get('company_comments') or kyc_record.company_comments,
            }
            # Procesar archivos si fueron proporcionados
            if post.get('company_identity_proof'):
                processed = self._process_file(post.get('company_identity_proof'))
                company_fields['company_identity_proof'] = processed['data']
                company_fields['company_identity_proof_filename'] = processed['filename']
            if post.get('company_address_proof'):
                processed = self._process_file(post.get('company_address_proof'))
                company_fields['company_address_proof'] = processed['data']
                company_fields['company_address_proof_filename'] = processed['filename']
            if post.get('legal_existence_doc'):
                processed = self._process_file(post.get('legal_existence_doc'))
                company_fields['legal_existence_doc'] = processed['data']
                company_fields['legal_existence_doc_filename'] = processed['filename']
            kyc_record.write(company_fields)

            # Procesar UBOs desde el paso 6 si se enviaron
            if any(key.startswith('ubo_name_') for key in post.keys()):
                # Eliminar UBOs existentes y crear los nuevos del post
                kyc_record.ubo_ids.unlink()
                ubos_created = False
                for key, value in post.items():
                    if key.startswith('ubo_name_') and value:
                        index = key.split('_')[-1]
                        email_key = f'ubo_email_{index}'
                        percentage_key = f'ubo_percentage_{index}'
                        if post.get(email_key) and post.get(percentage_key):
                            kyc_record.env['kyc.ubo'].create({
                                'kyc_id': kyc_record.id,
                                'name': value,
                                'email': post[email_key],
                                'ownership_percentage': float(post[percentage_key]),
                            })
                            ubos_created = True
                if not ubos_created:
                    raise ValidationError('Debe proporcionar al menos un Beneficiario Final con participación mayor al 10% para inversión empresarial.')

        # Aceptaciones legales ya guardadas, validar desde DB
        if not kyc_record.accepted_semilla_commitment or not kyc_record.accepted_confidentiality:
            raise ValidationError('Debe aceptar ambos términos legales antes de enviar.')

        # Cambiar estado a submitted
        kyc_record.action_submit()

        return request.render('ada_semilla_kyc.kyc_submitted_template', {
            'message': 'Su solicitud KYC ha sido enviada exitosamente para revisión.'
        })

    @http.route('/my/kyc/save_semilla', type='http', auth='user', methods=['POST'], csrf=False)
    def save_semilla(self):
        data = request.httprequest.get_json()
        accepted = data.get('accepted')
        kyc_record = request.env['kyc.kyc'].search([('user_id', '=', request.env.uid)], limit=1)
        if not kyc_record:
            kyc_record = request.env['kyc.kyc'].create({'user_id': request.env.uid})
        kyc_record.write({'accepted_semilla_commitment': accepted})
        return request.make_response('{"success": true}', headers=[('Content-Type', 'application/json')])

    @http.route('/my/kyc/save_confidentiality', type='http', auth='user', methods=['POST'], csrf=False)
    def save_confidentiality(self):
        data = request.httprequest.get_json()
        accepted = data.get('accepted')
        kyc_record = request.env['kyc.kyc'].search([('user_id', '=', request.env.uid)], limit=1)
        if not kyc_record:
            kyc_record = request.env['kyc.kyc'].create({'user_id': request.env.uid})
        kyc_record.write({'accepted_confidentiality': accepted})
        return request.make_response('{"success": true}', headers=[('Content-Type', 'application/json')])

    @http.route('/my/kyc/save_personal_data', type='http', auth='user', methods=['POST'], csrf=False)
    def save_personal_data(self):
        data = request.httprequest.get_json()
        kyc_record = request.env['kyc.kyc'].search([('user_id', '=', request.env.uid)], limit=1)
        if not kyc_record:
            kyc_record = request.env['kyc.kyc'].create({'user_id': request.env.uid})
        kyc_record.write({
            'name': data.get('name'),
            'birth_date': data.get('birth_date'),
            'marital_status': data.get('marital_status'),
            'profession': data.get('profession'),
            'phone': data.get('phone'),
            'email': data.get('email'),
            'id_type': data.get('id_type'),
            'id_number': data.get('id_number'),
            'address': data.get('address'),
        })

        # Send email notification to validators when personal data is completed (step 3)
        self._send_step3_completion_email_to_validators(kyc_record)

        return request.make_response('{"success": true}', headers=[('Content-Type', 'application/json')])

    @http.route('/my/kyc/save_investment_type', type='http', auth='user', methods=['POST'], csrf=False)
    def save_investment_type(self):
        data = request.httprequest.get_json()
        investment_type = data.get('investment_type')
        kyc_record = request.env['kyc.kyc'].search([('user_id', '=', request.env.uid)], limit=1)
        if not kyc_record:
            kyc_record = request.env['kyc.kyc'].create({'user_id': request.env.uid})
        kyc_record.write({'investment_type': investment_type})
        return request.make_response('{"success": true}', headers=[('Content-Type', 'application/json')])

    @http.route('/my/kyc/save_ubos', type='http', auth='user', methods=['POST'], csrf=False)
    def save_ubos(self):
        data = request.httprequest.get_json()
        ubos = data.get('ubos', [])
        kyc_record = request.env['kyc.kyc'].search([('user_id', '=', request.env.uid)], limit=1)
        if not kyc_record:
            kyc_record = request.env['kyc.kyc'].create({'user_id': request.env.uid})

        # Eliminar UBOs existentes
        kyc_record.ubo_ids.unlink()

        # Crear nuevos UBOs
        for ubo_data in ubos:
            if ubo_data.get('name') and ubo_data.get('email') and ubo_data.get('percentage'):
                kyc_record.env['kyc.ubo'].create({
                    'kyc_id': kyc_record.id,
                    'name': ubo_data['name'],
                    'email': ubo_data['email'],
                    'ownership_percentage': float(ubo_data['percentage']),
                })

        return request.make_response('{"success": true}', headers=[('Content-Type', 'application/json')])

    @http.route('/my/kyc/submit_ubos', type='http', auth='user', website=True, methods=['POST'], csrf=False)
    def submit_ubos(self, **post):
        kyc_record = request.env['kyc.kyc'].search([('user_id', '=', request.env.uid)], limit=1)
        if not kyc_record:
            kyc_record = request.env['kyc.kyc'].create({'user_id': request.env.uid})

        # Validar que el estado permita envío
        if kyc_record.state != 'draft':
            raise ValidationError('No se puede enviar la solicitud en este estado. El formulario debe estar en modo borrador.')

        # Validar que investment_type sea company
        investment_type = kyc_record.investment_type
        if investment_type != 'company':
            raise ValidationError('Esta ruta solo es válida para inversiones empresariales.')

        # Eliminar UBOs existentes y crear los nuevos del post
        kyc_record.ubo_ids.unlink()
        ubos_created = False
        for key, value in post.items():
            if key.startswith('ubo_name_') and value:
                index = key.split('_')[-1]
                email_key = f'ubo_email_{index}'
                percentage_key = f'ubo_percentage_{index}'
                if post.get(email_key) and post.get(percentage_key):
                    kyc_record.env['kyc.ubo'].create({
                        'kyc_id': kyc_record.id,
                        'name': value,
                        'email': post[email_key],
                        'ownership_percentage': float(post[percentage_key]),
                    })
                    ubos_created = True
        if not ubos_created:
            raise ValidationError('Debe proporcionar al menos un Beneficiario Final con participación mayor al 10%.')

        # Cambiar estado a submitted
        kyc_record.action_submit()

        return request.render('ada_semilla_kyc.kyc_submitted_template', {
            'message': 'Su solicitud KYC ha sido enviada exitosamente para revisión.'
        })

    @http.route('/my/kyc/save_company_data', type='http', auth='user', methods=['POST'], csrf=False)
    def save_company_data(self):
        kyc_record = request.env['kyc.kyc'].search([('user_id', '=', request.env.uid)], limit=1)
        if not kyc_record:
            kyc_record = request.env['kyc.kyc'].create({'user_id': request.env.uid})

        # Handle both JSON and FormData
        if request.httprequest.content_type.startswith('multipart/form-data'):
            # Handle FormData
            company_fields = {
                'company_name': request.httprequest.form.get('company_name'),
                'company_registration': request.httprequest.form.get('company_registration'),
                'company_position': request.httprequest.form.get('company_position'),
                'company_website': request.httprequest.form.get('company_website'),
                'company_address': request.httprequest.form.get('company_address'),
                'company_wallet_address': request.httprequest.form.get('company_wallet_address'),
                'company_comments': request.httprequest.form.get('company_comments'),
            }

            # Process files
            if request.httprequest.files.get('company_identity_proof'):
                processed = self._process_file(request.httprequest.files.get('company_identity_proof'))
                company_fields['company_identity_proof'] = processed['data']
                company_fields['company_identity_proof_filename'] = processed['filename']

            if request.httprequest.files.get('company_address_proof'):
                processed = self._process_file(request.httprequest.files.get('company_address_proof'))
                company_fields['company_address_proof'] = processed['data']
                company_fields['company_address_proof_filename'] = processed['filename']

            if request.httprequest.files.get('legal_existence_doc'):
                processed = self._process_file(request.httprequest.files.get('legal_existence_doc'))
                company_fields['legal_existence_doc'] = processed['data']
                company_fields['legal_existence_doc_filename'] = processed['filename']
        else:
            # Handle JSON (fallback)
            data = request.httprequest.get_json()
            company_fields = {
                'company_name': data.get('company_name'),
                'company_registration': data.get('company_registration'),
                'company_position': data.get('company_position'),
                'company_website': data.get('company_website'),
                'company_address': data.get('company_address'),
                'company_wallet_address': data.get('company_wallet_address'),
                'company_comments': data.get('company_comments'),
            }

        kyc_record.write(company_fields)

        return request.make_response('{"success": true}', headers=[('Content-Type', 'application/json')])

    @http.route('/my/kyc/reset_to_draft', type='http', auth='user', website=True)
    def reset_to_draft(self, **kwargs):
        kyc_record = request.env['kyc.kyc'].search([('user_id', '=', request.env.uid)], limit=1)
        if kyc_record and kyc_record.state == 'rejected':
            kyc_record.write({'state': 'draft'})
        return request.redirect('/my/kyc')

    def _send_step3_completion_email_to_validators(self, kyc_record):
        """Send email notification to validators when step 3 (personal data) is completed"""
        # Get active validators
        validators = request.env['kyc.validator'].search([('active', '=', True)])
        if not validators:
            return

        # Use email template
        template = request.env.ref('ada_semilla_kyc.mail_template_kyc_step3_completed', raise_if_not_found=False)
        if not template:
            return

        # Send email to each validator
        for validator in validators:
            # Send using template with validator email in context
            template.sudo().with_context(validator_email=validator.partner_email).send_mail(
                kyc_record.id,
                force_send=True,
                email_values={'email_to': validator.partner_email}
            )

    def _process_file(self, file_field):
        if file_field and hasattr(file_field, 'filename'):
            filename = file_field.filename
            file_content = file_field.read()
            data = base64.b64encode(file_content)
            return {
                'data': data,
                'filename': filename,
            }
        return False
