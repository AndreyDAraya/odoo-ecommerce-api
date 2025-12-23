# -*- coding: utf-8 -*-
import logging
import requests
from werkzeug.urls import url_join

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError

_logger = logging.getLogger(__name__)

class PaymentProvider(models.Model):
    _inherit = 'payment.provider'

    code = fields.Selection(
        selection_add=[('tilopay', 'TiloPay')], ondelete={'tilopay': 'set default'}
    )
    tilopay_api_user = fields.Char(
        string="API User", required_if_provider='tilopay', groups='base.group_system'
    )
    tilopay_api_password = fields.Char(
        string="API Password", required_if_provider='tilopay', groups='base.group_system'
    )
    tilopay_api_key = fields.Char(
        string="API Key", required_if_provider='tilopay', groups='base.group_system'
    )

    def _tilopay_get_api_url(self):
        """ Return the base API URL for TiloPay. """
        self.ensure_one()
        return "https://app.tilopay.com/api/v1/"

    def _tilopay_make_request(self, endpoint, payload=None, method='POST'):
        """ Make a request to the TiloPay API.

        :param str endpoint: The endpoint to be reached.
        :param dict payload: The payload of the request.
        :param str method: The HTTP method to use.
        :return: The JSON response.
        :rtype: dict
        """
        self.ensure_one()
        url = url_join(self._tilopay_get_api_url(), endpoint)
        
        # 1. Authenticate to get token
        auth_payload = {
            'apiuser': self.tilopay_api_user,
            'password': self.tilopay_api_password,
        }
        try:
            auth_response = requests.post(
                url_join(self._tilopay_get_api_url(), 'login'),
                json=auth_payload,
                timeout=10
            )
            auth_response.raise_for_status()
            auth_data = auth_response.json()
            access_token = auth_data.get('access_token')
            if not access_token:
                raise ValidationError("TiloPay: " + _("Failed to retrieve access token."))
        except requests.exceptions.RequestException as e:
            _logger.exception("TiloPay: Authentication failed.")
            raise ValidationError("TiloPay: " + _("Could not authenticate with TiloPay."))

        # 2. Make the specific request
        headers = {
            'Authorization': f'Bearer {access_token}',
            'Content-Type': 'application/json',
        }
        
        try:
            if method == 'GET':
                response = requests.get(url, params=payload, headers=headers, timeout=10)
            else:
                response = requests.post(url, json=payload, headers=headers, timeout=10)
            
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            _logger.exception("TiloPay: Request failed.")
            raise ValidationError("TiloPay: " + _("Communication with the API failed."))

