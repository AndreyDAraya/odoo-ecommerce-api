# -*- coding: utf-8 -*-
import logging
import pprint

from odoo import http
from odoo.http import request

_logger = logging.getLogger(__name__)

class TiloPayController(http.Controller):
    _return_url = '/payment/tilopay/return'

    @http.route(_return_url, type='http', auth='public', methods=['GET', 'POST'], csrf=False, save_session=False)
    def tilopay_return(self, **data):
        """ Process the return from TiloPay. """
        _logger.info("TiloPay: Entering return callback with data:\n%s", pprint.pformat(data))
        
        # TiloPay returns 'order' which matches our 'reference'
        reference = data.get('order')
        if not reference:
             _logger.warning("TiloPay: Received callback with no order reference.")
             return request.redirect('/payment/status')
        
        tx = request.env['payment.transaction'].sudo().search([('reference', '=', reference)], limit=1)
        if not tx:
             _logger.warning("TiloPay: Received callback for unknown transaction reference: %s", reference)
             return request.redirect('/payment/status')

        # Handle the feedback
        tx._handle_feedback_data('tilopay', data)

        return request.redirect('/payment/status')
