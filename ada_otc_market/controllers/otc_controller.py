# -*- coding: utf-8 -*-
from odoo import http
from odoo.http import request
from odoo.addons.portal.controllers.portal import CustomerPortal
import json
import logging

_logger = logging.getLogger(__name__)


class OtcCustomerPortal(CustomerPortal):
    """Extend portal to add OTC Market counters"""
    
    def _prepare_home_portal_values(self, counters):
        values = super()._prepare_home_portal_values(counters)
        if 'otc_order_count' in counters:
            values['otc_order_count'] = request.env['otc.order'].search_count([
                ('user_id', '=', request.env.user.id),
                ('status', 'in', ['open', 'partial'])
            ])
        if 'otc_trade_count' in counters:
            values['otc_trade_count'] = request.env['otc.trade'].search_count([
                '|',
                ('buyer_id', '=', request.env.user.id),
                ('seller_id', '=', request.env.user.id),
                ('status', 'in', ['pending', 'payment_sent', 'tokens_sent'])
            ])
        return values


class OtcController(http.Controller):
    """OTC Market API Controller"""

    # =========================================================
    # FRONTEND PAGES
    # =========================================================

    @http.route('/my/otc', type='http', auth='user', website=True)
    def otc_market_dashboard(self, **kw):
        """Render the OTC Market dashboard"""
        return request.render('ada_otc_market.otc_market_dashboard_template', {
            'user': request.env.user,
            'page_name': 'otc_market',
        })

    # =========================================================
    # API ENDPOINTS
    # =========================================================

    @http.route('/my/otc/config', type='json', auth='user')
    def get_otc_config(self):
        """Return OTC market configuration"""
        params = request.env['ir.config_parameter'].sudo()
        
        return {
            'arbitratorWallet': params.get_param('otc.arbitrator_wallet', ''),
            'buyPrice': float(params.get_param('otc.buy_price', 0.50)),
            'sellPrice': float(params.get_param('otc.sell_price', 0.85)),
            'marketPrice': float(params.get_param('otc.market_price', 0.75)),
            'minTradeAmount': float(params.get_param('otc.min_trade_amount', 100)),
            'maxTradeAmount': float(params.get_param('otc.max_trade_amount', 100000)),
            'tradeFeePercent': float(params.get_param('otc.trade_fee_percent', 0)),
            'semTokenAddress': params.get_param('otc.sem_token_address', ''),
            'usdcAddress': params.get_param('otc.usdc_address', '0xB97EF9Ef8734C71904D8002F8b6Bc66Dd9c48a6E'),
            'usdtAddress': params.get_param('otc.usdt_address', '0x9702230A8Ea53601f5cD2dc00fDBc13d4dF4A8c7'),
        }

    @http.route('/my/otc/orders', type='json', auth='user')
    def get_order_book(self, order_type=None, include_arbitrator=True):
        """Get open orders for the order book"""
        try:
            orders = request.env['otc.order'].sudo().get_order_book(
                order_type=order_type,
                include_arbitrator=include_arbitrator
            )
            return {'status': 'success', 'orders': orders}
        except Exception as e:
            _logger.error(f"Error fetching order book: {e}")
            return {'status': 'error', 'message': str(e)}

    @http.route('/my/otc/orders/my', type='json', auth='user')
    def get_my_orders(self):
        """Get current user's orders"""
        try:
            orders = request.env['otc.order'].sudo().search([
                ('user_id', '=', request.env.user.id)
            ], order='create_date desc', limit=50)
            
            data = [{
                'id': o.id,
                'name': o.name,
                'order_type': o.order_type,
                'amount': o.amount,
                'remaining_amount': o.remaining_amount,
                'price_usd': o.price_usd,
                'total_usd': o.total_usd,
                'status': o.status,
                'is_arbitrator': o.is_arbitrator,
                'expiration_date': o.expiration_date,
                'create_date': o.create_date,
            } for o in orders]
            
            return {'status': 'success', 'orders': data}
        except Exception as e:
            _logger.error(f"Error fetching user orders: {e}")
            return {'status': 'error', 'message': str(e)}

    @http.route('/my/otc/order/create', type='json', auth='user')
    def create_order(self, order_type, amount, price_usd, wallet_address, payment_method='crypto', publish=True):
        """Create a new OTC order"""
        try:
            # Validate amount
            params = request.env['ir.config_parameter'].sudo()
            min_amount = float(params.get_param('otc.min_trade_amount', 100))
            max_amount = float(params.get_param('otc.max_trade_amount', 100000))
            
            amount = float(amount)
            price_usd = float(price_usd)
            
            if amount < min_amount:
                return {'status': 'error', 'message': f'Minimum trade amount is {min_amount} SEM'}
            if amount > max_amount:
                return {'status': 'error', 'message': f'Maximum trade amount is {max_amount} SEM'}
            
            # Check KYC
            kyc = request.env['web3.dex.kyc'].sudo().search([
                ('wallet_address', '=ilike', wallet_address),
                ('status', '=', 'approved')
            ], limit=1)
            
            if not kyc:
                return {'status': 'error', 'message': 'KYC approval required. Please complete verification first.'}
            
            # Create order
            order = request.env['otc.order'].sudo().create({
                'order_type': order_type,
                'amount': amount,
                'price_usd': price_usd,
                'wallet_address': wallet_address,
                'payment_method': payment_method,
                'user_id': request.env.user.id,
            })
            
            # Publish if requested
            if publish:
                order.action_publish()
            
            return {
                'status': 'success',
                'order_id': order.id,
                'order_name': order.name,
                'order_status': order.status
            }
        except Exception as e:
            _logger.error(f"Error creating order: {e}")
            return {'status': 'error', 'message': str(e)}

    @http.route('/my/otc/order/cancel', type='json', auth='user')
    def cancel_order(self, order_id):
        """Cancel an order"""
        try:
            order = request.env['otc.order'].sudo().browse(int(order_id))
            
            if not order.exists():
                return {'status': 'error', 'message': 'Order not found'}
            
            if order.user_id.id != request.env.user.id:
                return {'status': 'error', 'message': 'You can only cancel your own orders'}
            
            order.action_cancel()
            return {'status': 'success', 'message': 'Order cancelled'}
        except Exception as e:
            _logger.error(f"Error cancelling order: {e}")
            return {'status': 'error', 'message': str(e)}

    @http.route('/my/otc/order/match', type='json', auth='user')
    def match_order(self, order_id, amount, wallet_address):
        """Match against an existing order"""
        try:
            target_order = request.env['otc.order'].sudo().browse(int(order_id))
            
            if not target_order.exists():
                return {'status': 'error', 'message': 'Order not found'}
            
            if target_order.status not in ('open', 'partial'):
                return {'status': 'error', 'message': 'Order is not available'}
            
            if target_order.user_id.id == request.env.user.id:
                return {'status': 'error', 'message': 'Cannot match your own order'}
            
            # Check KYC
            kyc = request.env['web3.dex.kyc'].sudo().search([
                ('wallet_address', '=ilike', wallet_address),
                ('status', '=', 'approved')
            ], limit=1)
            
            if not kyc:
                return {'status': 'error', 'message': 'KYC approval required'}
            
            amount = float(amount)
            
            # Create counter order
            counter_type = 'sell' if target_order.order_type == 'buy' else 'buy'
            counter_order = request.env['otc.order'].sudo().create({
                'order_type': counter_type,
                'amount': amount,
                'price_usd': target_order.price_usd,
                'wallet_address': wallet_address,
                'user_id': request.env.user.id,
                'status': 'open',
                'remaining_amount': amount,
            })
            
            # Execute match
            trade = target_order.action_match_order(counter_order)
            
            return {
                'status': 'success',
                'trade_id': trade.id,
                'trade_name': trade.name,
                'amount': trade.amount,
                'price_usd': trade.price_usd,
                'total_usd': trade.total_usd,
            }
        except Exception as e:
            _logger.error(f"Error matching order: {e}")
            return {'status': 'error', 'message': str(e)}

    @http.route('/my/otc/trades', type='json', auth='user')
    def get_my_trades(self):
        """Get current user's trades"""
        try:
            trades = request.env['otc.trade'].sudo().search([
                '|',
                ('buyer_id', '=', request.env.user.id),
                ('seller_id', '=', request.env.user.id)
            ], order='create_date desc', limit=50)
            
            data = [{
                'id': t.id,
                'name': t.name,
                'amount': t.amount,
                'price_usd': t.price_usd,
                'total_usd': t.total_usd,
                'status': t.status,
                'is_buyer': t.buyer_id.id == request.env.user.id,
                'counterparty_wallet': t.seller_wallet if t.buyer_id.id == request.env.user.id else t.buyer_wallet,
                'payment_tx_hash': t.payment_tx_hash,
                'token_tx_hash': t.token_tx_hash,
                'create_date': t.create_date,
            } for t in trades]
            
            return {'status': 'success', 'trades': data}
        except Exception as e:
            _logger.error(f"Error fetching trades: {e}")
            return {'status': 'error', 'message': str(e)}

    @http.route('/my/otc/trade/confirm_payment', type='json', auth='user')
    def confirm_payment(self, trade_id, tx_hash=None):
        """Buyer confirms payment sent"""
        try:
            trade = request.env['otc.trade'].sudo().browse(int(trade_id))
            
            if not trade.exists():
                return {'status': 'error', 'message': 'Trade not found'}
            
            if trade.buyer_id.id != request.env.user.id:
                return {'status': 'error', 'message': 'Only the buyer can confirm payment'}
            
            trade.action_confirm_payment(tx_hash=tx_hash)
            return {'status': 'success', 'message': 'Payment confirmed'}
        except Exception as e:
            _logger.error(f"Error confirming payment: {e}")
            return {'status': 'error', 'message': str(e)}

    @http.route('/my/otc/trade/confirm_tokens', type='json', auth='user')
    def confirm_tokens(self, trade_id, tx_hash=None):
        """Seller confirms tokens sent"""
        try:
            trade = request.env['otc.trade'].sudo().browse(int(trade_id))
            
            if not trade.exists():
                return {'status': 'error', 'message': 'Trade not found'}
            
            if trade.seller_id.id != request.env.user.id:
                return {'status': 'error', 'message': 'Only the seller can confirm token transfer'}
            
            trade.action_confirm_tokens(tx_hash=tx_hash)
            return {'status': 'success', 'message': 'Token transfer confirmed'}
        except Exception as e:
            _logger.error(f"Error confirming tokens: {e}")
            return {'status': 'error', 'message': str(e)}

    @http.route('/my/otc/trade/complete', type='json', auth='user')
    def complete_trade(self, trade_id):
        """Mark trade as completed"""
        try:
            trade = request.env['otc.trade'].sudo().browse(int(trade_id))
            
            if not trade.exists():
                return {'status': 'error', 'message': 'Trade not found'}
            
            if trade.buyer_id.id != request.env.user.id and trade.seller_id.id != request.env.user.id:
                return {'status': 'error', 'message': 'Not authorized'}
            
            trade.action_complete()
            return {'status': 'success', 'message': 'Trade completed'}
        except Exception as e:
            _logger.error(f"Error completing trade: {e}")
            return {'status': 'error', 'message': str(e)}

    # =========================================================
    # ARBITRATOR QUICK TRADE
    # =========================================================

    @http.route('/my/otc/arbitrator/buy', type='json', auth='user')
    def buy_from_arbitrator(self, amount, wallet_address):
        """Buy SEM from arbitrator at fixed price"""
        try:
            params = request.env['ir.config_parameter'].sudo()
            arbitrator_wallet = params.get_param('otc.arbitrator_wallet', '')
            sell_price = float(params.get_param('otc.sell_price', 0.85))
            
            if not arbitrator_wallet:
                return {'status': 'error', 'message': 'Arbitrator not configured'}
            
            # Check KYC
            kyc = request.env['web3.dex.kyc'].sudo().search([
                ('wallet_address', '=ilike', wallet_address),
                ('status', '=', 'approved')
            ], limit=1)
            
            if not kyc:
                return {'status': 'error', 'message': 'KYC approval required'}
            
            amount = float(amount)
            
            # Find or create arbitrator sell order
            arb_order = request.env['otc.order'].sudo().search([
                ('wallet_address', '=ilike', arbitrator_wallet),
                ('order_type', '=', 'sell'),
                ('is_arbitrator', '=', True),
                ('status', 'in', ['open', 'partial']),
                ('remaining_amount', '>=', amount)
            ], limit=1)
            
            if not arb_order:
                # Create arbitrator sell order on the fly
                arb_user = request.env['res.users'].sudo().search([('login', '=', 'admin')], limit=1)
                arb_order = request.env['otc.order'].sudo().create({
                    'order_type': 'sell',
                    'amount': amount,
                    'remaining_amount': amount,
                    'price_usd': sell_price,
                    'wallet_address': arbitrator_wallet,
                    'user_id': arb_user.id if arb_user else request.env.ref('base.user_admin').id,
                    'is_arbitrator': True,
                    'status': 'open',
                })
            
            # Create buyer order and match
            buyer_order = request.env['otc.order'].sudo().create({
                'order_type': 'buy',
                'amount': amount,
                'remaining_amount': amount,
                'price_usd': sell_price,
                'wallet_address': wallet_address,
                'user_id': request.env.user.id,
                'status': 'open',
            })
            
            trade = buyer_order.action_match_order(arb_order)
            
            return {
                'status': 'success',
                'trade_id': trade.id,
                'trade_name': trade.name,
                'amount': trade.amount,
                'price_usd': trade.price_usd,
                'total_usd': trade.total_usd,
                'arbitrator_wallet': arbitrator_wallet,
            }
        except Exception as e:
            _logger.error(f"Error buying from arbitrator: {e}")
            return {'status': 'error', 'message': str(e)}

    @http.route('/my/otc/arbitrator/sell', type='json', auth='user')
    def sell_to_arbitrator(self, amount, wallet_address):
        """Sell SEM to arbitrator at fixed price"""
        try:
            params = request.env['ir.config_parameter'].sudo()
            arbitrator_wallet = params.get_param('otc.arbitrator_wallet', '')
            buy_price = float(params.get_param('otc.buy_price', 0.50))
            
            if not arbitrator_wallet:
                return {'status': 'error', 'message': 'Arbitrator not configured'}
            
            # Check KYC
            kyc = request.env['web3.dex.kyc'].sudo().search([
                ('wallet_address', '=ilike', wallet_address),
                ('status', '=', 'approved')
            ], limit=1)
            
            if not kyc:
                return {'status': 'error', 'message': 'KYC approval required'}
            
            amount = float(amount)
            
            # Find or create arbitrator buy order
            arb_order = request.env['otc.order'].sudo().search([
                ('wallet_address', '=ilike', arbitrator_wallet),
                ('order_type', '=', 'buy'),
                ('is_arbitrator', '=', True),
                ('status', 'in', ['open', 'partial']),
                ('remaining_amount', '>=', amount)
            ], limit=1)
            
            if not arb_order:
                arb_user = request.env['res.users'].sudo().search([('login', '=', 'admin')], limit=1)
                arb_order = request.env['otc.order'].sudo().create({
                    'order_type': 'buy',
                    'amount': amount,
                    'remaining_amount': amount,
                    'price_usd': buy_price,
                    'wallet_address': arbitrator_wallet,
                    'user_id': arb_user.id if arb_user else request.env.ref('base.user_admin').id,
                    'is_arbitrator': True,
                    'status': 'open',
                })
            
            # Create seller order and match
            seller_order = request.env['otc.order'].sudo().create({
                'order_type': 'sell',
                'amount': amount,
                'remaining_amount': amount,
                'price_usd': buy_price,
                'wallet_address': wallet_address,
                'user_id': request.env.user.id,
                'status': 'open',
            })
            
            trade = seller_order.action_match_order(arb_order)
            
            return {
                'status': 'success',
                'trade_id': trade.id,
                'trade_name': trade.name,
                'amount': trade.amount,
                'price_usd': trade.price_usd,
                'total_usd': trade.total_usd,
                'arbitrator_wallet': arbitrator_wallet,
            }
        except Exception as e:
            _logger.error(f"Error selling to arbitrator: {e}")
            return {'status': 'error', 'message': str(e)}
