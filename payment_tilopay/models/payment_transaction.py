# -*- coding: utf-8 -*-
import logging
from werkzeug import urls

from odoo import _, api, models, fields
from odoo.exceptions import ValidationError
from odoo.addons.payment import utils as payment_utils

_logger = logging.getLogger(__name__)

class PaymentTransaction(models.Model):
    _inherit = 'payment.transaction'

    def action_tilopay_sync_status(self):
        """ Manual sync of transaction status from TiloPay. """
        self.ensure_one()
        if self.provider_code != 'tilopay' or self.state not in ['pending', 'draft']:
            return
            
        url = 'consult'
        payload = {
            'key': self.provider_id.tilopay_api_key,
            'orderNumber': self.reference,
        }
        _logger.info("TiloPay: Syncing status for %s", self.reference)
        try:
            response_data = self.provider_id._tilopay_make_request(url, payload=payload)
            _logger.info("TiloPay: Consult response for %s: %s", self.reference, response_data)
            
            # Use handle_feedback_data to process the result
            self._handle_feedback_data('tilopay', response_data)
        except Exception as e:
            _logger.error("TiloPay: Status sync failed for %s: %s", self.reference, e)

    def _get_specific_processing_values(self, processing_values):
        """ Override of payment to return the processing values.

        Note: TiloPay requires a server-side call to get the redirect URL.
        """
        res = super()._get_specific_processing_values(processing_values)
        if self.provider_code != 'tilopay':
            return res

        # 1. Prepare Payload
        base_url = self.provider_id.get_base_url()
        return_url = urls.url_join(base_url, '/payment/tilopay/return')
        
        # Format amount to string if needed, or TiloPay takes float/int? 
        # Documentation said "amount": 100.00 usually.
        # It seems it takes a number or string. Let's use string to be safe or float.
        # "amount": 12.34
        
        # Split partner name and ensure we have at least something for both
        partner_name = self.partner_name or ""
        name_parts = partner_name.split(' ', 1)
        first_name = name_parts[0] or "Customer"
        last_name = name_parts[1] if len(name_parts) > 1 else (self.partner_id.name or "Customer").split(' ')[-1]
        if last_name == first_name or not last_name:
            last_name = "N/A"

        # Sanitize phone: ensure it has the country code for TiloPay (e.g., 506 for CR)
        phone = self.partner_phone or ""
        # Remove non-digits
        phone = "".join(filter(str.isdigit, phone))
        if self.partner_country_id.code == 'CR' and phone and not phone.startswith('506'):
            phone = f"506{phone}"
        if not phone:
            phone = "00000000"

        # Sanitize address: TiloPay might have length or char limits
        address = self.partner_address or self.partner_id.contact_address or "San Jose, CR"
        address = address[:100] # Limit to 100 chars just in case

        payload = {
            'key': self.provider_id.tilopay_api_key,
            'amount': self.amount,
            'currency': self.currency_id.name,
            'orderNumber': self.reference,
            'description': f"Order {self.reference}",
            'billToFirstName': first_name,
            'billToLastName': last_name,
            'billToAddress': address,
            'billToCity': self.partner_city or "SAN JOSE",
            'billToState': self.partner_state_id.name or "San José" if self.partner_state_id else "San José",
            'billToZipPostCode': self.partner_zip or "10101",
            'billToCountry': self.partner_country_id.code or "CR",
            'billToTelephone': phone,
            'billToEmail': self.partner_email or self.partner_id.email or "customer@example.com",
            'redirect': return_url,
            'platform': 'api',
            'capture': '1', # Auto capture
            'subscription': '0',
            'hashVersion': 'V2',
        }

        # 2. Make API Call to get Redirect URL
        _logger.info("TiloPay: Processing transaction [%s], sending payload: %s", self.reference, payload)
        try:
            response_data = self.provider_id._tilopay_make_request('processPayment', payload=payload)
            _logger.info("TiloPay: Received response: %s", response_data)
        except ValidationError as e:
            raise e
        
        # 3. Extract URL
        # Response example: {"type": "100", "html": "...", "url": "https://secure.tilopay.com/..."}
        full_url = response_data['url']
        _logger.info("TiloPay: Parsing full_url: %s", full_url)
        
        # Prepare variables
        res['tilopay_full_url'] = full_url
        res['tilopay_form_action'] = full_url
        res['tilopay_params'] = {}

        if '?' in full_url:
            base_url, query = full_url.split('?', 1)
            # Parse query parameters into a dict
            from urllib.parse import parse_qs, unquote
            # parse_qs returns lists. We flatten them.
            params = {k: v[0] for k, v in parse_qs(query).items()}
            
            res['tilopay_form_action'] = base_url
            res['tilopay_params'] = params
            _logger.info("TiloPay: Parsed action: %s, params: %s", base_url, params)
        else:
            _logger.warning("TiloPay: No query params found in URL.")
            
        return res

    def _get_specific_rendering_values(self, processing_values):
        """ Override of payment to return the TiloPay-specific rendering values. """
        res = super()._get_specific_rendering_values(processing_values)
        if self.provider_code != 'tilopay':
            return res

        # Values prepared in _get_specific_processing_values are in processing_values
        res.update({
            'tilopay_full_url': processing_values.get('tilopay_full_url'),
            'tilopay_form_action': processing_values.get('tilopay_form_action'),
            'tilopay_params': processing_values.get('tilopay_params'),
        })
        return res

    def _handle_feedback_data(self, provider_code, data):
        """ Override of payment to process the feedback data. """
        if provider_code != 'tilopay':
            return super()._handle_feedback_data(provider_code, data)

        _logger.info("TiloPay: Handling feedback data: %s", data)
        self.ensure_one()
        
        if data.get('wp_cancel') == 'yes':
            self._set_canceled(_("The payment was manually cancelled by the user."))
            _logger.info("TiloPay: Transaction %s cancelled by the user.", self.reference)
            return

        status_code = data.get('code')
        description = data.get('description')
        
        if status_code == '1':
            # Save the TiloPay transaction ID as the provider reference
            self.provider_reference = data.get('tilopay-transaction') or data.get('tpt')
            self._set_done()
            _logger.info("TiloPay: Transaction %s confirmed (TiloPay Ref: %s).", self.reference, self.provider_reference)
        else:
            # Professional error messaging and cleaning
            error_description = description or _('Unknown error')
            
            # Clean common prefixes from TiloPay (e.g., "330La transaccion..." -> "La transaccion...")
            if error_description and len(error_description) > 3 and error_description[:3].isdigit():
                error_description = error_description[3:].strip()

            # Handle specific status codes with friendly messages
            if status_code == '51':
                error_msg = _("The payment was declined due to insufficient funds. Please check your account balance or use a different payment method.")
            elif status_code == '82':
                error_msg = _("The CVV code is invalid. Please check the security code on the back of your card and try again.")
            elif status_code in ('41', '43'):
                error_msg = _("This card has been reported as lost or stolen. For security reasons, please use a different payment method or contact your bank issuer.")
            elif status_code == '05':
                error_msg = _("Your bank has declined the transaction. Please contact your card issuer or try a different card.")
            elif status_code == '12':
                 error_msg = _("The transaction is invalid. Please verify your card details and try again.")
            elif status_code:
                # General bank rejection
                error_msg = _("Payment rejected by the bank: %s") % error_description
            else:
                error_msg = _("The transaction could not be completed at this time. Please try again later or use a different card.")
            
            self._set_error(error_msg)
            _logger.warning("TiloPay: Transaction %s failed. Code: %s, Message: %s", self.reference, status_code, error_description)

    def _send_refund_request(self, amount_to_refund=None):
        """ Override of payment to send a refund request to TiloPay. """
        url = 'processModification'
        # TiloPay expects positive amount for refunds in the modification endpoint
        # Odoo's amount_to_refund is negative usually, but the param passed here is positive.
        payload = {
            'orderNumber': self.source_transaction_id.reference,
            'amount': str(abs(amount_to_refund or self.amount)),
            'type': '2', # 2 = Refund
            'key': self.provider_id.tilopay_api_key,
        }
        _logger.info("TiloPay: Sending refund request for transaction %s: %s", self.reference, payload)
        response_data = self.provider_id._tilopay_make_request(url, payload=payload)
        _logger.info("TiloPay: Refund response for %s: %s", self.reference, response_data)
        
        # Process refund response
        # Example response: {"code":1, "description":"Approved", ...}
        if response_data.get('code') == 1:
            self.provider_reference = response_data.get('tilopay-transaction') or response_data.get('tpt')
            self._handle_feedback_data('tilopay', response_data)
        else:
            error_msg = response_data.get('description', 'Unknown error')
            _logger.error("TiloPay: Refund failed for %s: %s", self.reference, error_msg)
            raise ValidationError(_("TiloPay refund failed: %s") % error_msg)

