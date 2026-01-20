# -*- coding: utf-8 -*-
import hashlib
import json
import logging
import secrets
import time

from odoo import http
from odoo.http import request, Response
from odoo.exceptions import AccessDenied

_logger = logging.getLogger(__name__)


class AuthApiController(http.Controller):
    """Authentication controller for e-commerce mobile app."""

    def _json_response(self, data, status=200):
        """Return a JSON response with proper headers."""
        return Response(
            json.dumps(data),
            status=status,
            headers={'Content-Type': 'application/json'},
        )

    def _error_response(self, message, status=400):
        """Return an error JSON response."""
        return self._json_response({'error': message, 'success': False}, status)

    def _generate_token(self, user_id):
        """Generate a simple access token."""
        timestamp = str(int(time.time()))
        random_part = secrets.token_hex(16)
        token_data = f"{user_id}:{timestamp}:{random_part}"
        return hashlib.sha256(token_data.encode()).hexdigest()

    def _validate_token(self):
        """Validate Bearer token and login user if valid."""
        auth_header = request.httprequest.headers.get('Authorization')
        if not auth_header or not auth_header.startswith('Bearer '):
            return False

        token = auth_header.split(' ')[1]
        user = request.env['res.users'].sudo().search([('access_token', '=', token)], limit=1)
        if user:
            # Manually set the uid for the request context
            # Odoo 19 uses request.update_env(user=user) or similar
            # For controllers, it's often enough to rely on sudo() but
            # some things check request.uid
            request.update_env(user=user)
            return True
        return False

    @http.route('/api/v1/auth/login', type='jsonrpc', auth='public', methods=['POST'], csrf=False)
    def login(self, email=None, password=None, **kwargs):
        """User login endpoint."""
        try:
            _logger.info("LOGIN START: email=%s", email)
            
            if not email or not password:
                return {'error': 'Email and password required', 'success': False}

            db = request.env.cr.dbname
            _logger.info("LOGIN: using database %s", db)

            # 1. Try Standard Session Authentication
            uid = None
            try:
                credential = {'login': email, 'password': password, 'type': 'password'}
                auth_info = request.session.authenticate(request.env, credential)
                uid = auth_info['uid']
            except AccessDenied:
                _logger.warning("LOGIN: session.authenticate raised AccessDenied")
            except Exception as e:
                _logger.error("LOGIN: session.authenticate error: %s", str(e))
            
            if not uid:
                return {'error': 'Invalid credentials', 'success': False}
                
            user = request.env['res.users'].sudo().browse(uid)
            token = self._generate_token(user.id)
            
            # Save token to user
            user.sudo().write({'access_token': token})

            return {
                'success': True,
                'data': {
                    'token': token,
                    'user': {
                        'id': user.id,
                        'name': user.name,
                        'email': user.login,
                    },
                },
            }

        except Exception as e:
            _logger.error("Login fatal error: %s", str(e))
            return {'error': str(e), 'success': False}

    @http.route('/api/v1/auth/register', type='jsonrpc', auth='public', methods=['POST'], csrf=False)
    def register(self, name=None, email=None, password=None, **kwargs):
        """User registration endpoint."""
        try:
            if not name or not email or not password:
                return {'error': 'Name, email and password required', 'success': False}

            # Check if user already exists
            existing = request.env['res.users'].sudo().search([
                ('login', '=', email)
            ], limit=1)

            if existing:
                return {'error': 'Email already registered', 'success': False}

            # Create partner first
            partner = request.env['res.partner'].sudo().create({
                'name': name,
                'email': email,
            })

            # Create user
            user = request.env['res.users'].sudo().create({
                'name': name,
                'login': email,
                'password': password,
                'partner_id': partner.id,
                'groups_id': [(6, 0, [request.env.ref('base.group_portal').id])],
            })

            token = self._generate_token(user.id)
            user.sudo().write({'access_token': token})

            return {
                'success': True,
                'data': {
                    'token': token,
                    'user': {
                        'id': user.id,
                        'name': user.name,
                        'email': user.login,
                    },
                },
            }
        except Exception as e:
            _logger.error("Registration error: %s", str(e))
            return {'error': str(e), 'success': False}

    @http.route('/api/v1/auth/profile', type='http', auth='public', methods=['GET'], csrf=False)
    def get_profile(self, **kwargs):
        """Get current user profile."""
        try:
            if not request.session.uid and not self._validate_token():
                return self._error_response('Authentication required', 401)
                
            user = request.env.user
            partner = user.partner_id

            return self._json_response({
                'success': True,
                'data': {
                    'id': user.id,
                    'name': user.name,
                    'email': user.login,
                    'phone': partner.phone or '',
                    'address': {
                        'street': partner.street or '',
                        'city': partner.city or '',
                        'country': partner.country_id.name if partner.country_id else '',
                    },
                },
            })
        except Exception as e:
            _logger.error("Profile error: %s", str(e))
            return self._error_response(str(e), 500)
