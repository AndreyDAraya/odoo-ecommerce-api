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

    @http.route('/api/v1/auth/login', type='json', auth='public', methods=['POST'], csrf=False)
    def login(self, **kwargs):
        """User login endpoint."""
        try:
            data = request.jsonrequest
            email = data.get('email')
            password = data.get('password')

            if not email or not password:
                return {'error': 'Email and password required', 'success': False}

            # Find user by login/email
            user = request.env['res.users'].sudo().search([
                ('login', '=', email)
            ], limit=1)

            if not user:
                return {'error': 'Invalid credentials', 'success': False}

            try:
                # Authenticate using Odoo's method
                request.env['res.users'].sudo()._check_credentials(password, {'interactive': False})
            except AccessDenied:
                return {'error': 'Invalid credentials', 'success': False}

            # Generate token and store it
            token = self._generate_token(user.id)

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
            _logger.error("Login error: %s", str(e))
            return {'error': str(e), 'success': False}

    @http.route('/api/v1/auth/register', type='json', auth='public', methods=['POST'], csrf=False)
    def register(self, **kwargs):
        """User registration endpoint."""
        try:
            data = request.jsonrequest
            name = data.get('name')
            email = data.get('email')
            password = data.get('password')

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

    @http.route('/api/v1/auth/profile', type='http', auth='user', methods=['GET'], csrf=False)
    def get_profile(self, **kwargs):
        """Get current user profile."""
        try:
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
