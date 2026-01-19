# -*- coding: utf-8 -*-
from odoo import models, fields, api
from odoo.exceptions import UserError, ValidationError
from datetime import timedelta


class OtcOrder(models.Model):
    _name = 'otc.order'
    _description = 'OTC Market Order'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'create_date desc'

    name = fields.Char(
        string='Reference',
        required=True,
        copy=False,
        readonly=True,
        default=lambda self: 'New'
    )
    
    # Order Details
    order_type = fields.Selection([
        ('buy', 'Buy SEM'),
        ('sell', 'Sell SEM'),
    ], string='Order Type', required=True, tracking=True)
    
    amount = fields.Float(
        string='Amount (SEM)',
        required=True,
        digits=(16, 6),
        tracking=True
    )
    
    price_usd = fields.Float(
        string='Price (USD)',
        required=True,
        digits=(16, 4),
        tracking=True,
        help="Price per SEM token in USD"
    )
    
    total_usd = fields.Float(
        string='Total (USD)',
        compute='_compute_total_usd',
        store=True,
        digits=(16, 2)
    )
    
    remaining_amount = fields.Float(
        string='Remaining Amount',
        digits=(16, 6),
        help="Amount not yet filled"
    )
    
    # Status
    status = fields.Selection([
        ('draft', 'Draft'),
        ('open', 'Open'),
        ('partial', 'Partially Filled'),
        ('filled', 'Filled'),
        ('cancelled', 'Cancelled'),
        ('expired', 'Expired'),
    ], string='Status', default='draft', tracking=True)
    
    # User & Wallet
    user_id = fields.Many2one(
        'res.users',
        string='User',
        default=lambda self: self.env.user,
        required=True,
        tracking=True
    )
    partner_id = fields.Many2one(
        'res.partner',
        related='user_id.partner_id',
        string='Contact',
        store=True
    )
    wallet_address = fields.Char(
        string='Wallet Address',
        required=True,
        index=True,
        tracking=True
    )
    
    # Arbitrator Flag
    is_arbitrator = fields.Boolean(
        string='Arbitrator Order',
        default=False,
        help="If true, this is a market-maker order from the arbitrator wallet"
    )
    
    # Expiration
    expiration_date = fields.Datetime(
        string='Expiration Date',
        default=lambda self: fields.Datetime.now() + timedelta(days=7),
        tracking=True
    )
    
    # Payment Method (for off-chain settlement)
    payment_method = fields.Selection([
        ('crypto', 'Cryptocurrency (USDC/USDT)'),
        ('bank', 'Bank Transfer'),
        ('other', 'Other'),
    ], string='Payment Method', default='crypto')
    
    # Related trades
    trade_ids = fields.One2many(
        'otc.trade',
        'order_id',
        string='Trades'
    )
    
    # Computed fields
    filled_amount = fields.Float(
        string='Filled Amount',
        compute='_compute_filled_amount',
        store=True,
        digits=(16, 6)
    )
    
    @api.depends('amount', 'price_usd')
    def _compute_total_usd(self):
        for order in self:
            order.total_usd = order.amount * order.price_usd
    
    @api.depends('trade_ids', 'trade_ids.amount', 'trade_ids.status')
    def _compute_filled_amount(self):
        for order in self:
            filled = sum(
                trade.amount for trade in order.trade_ids 
                if trade.status == 'completed'
            )
            order.filled_amount = filled
    
    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', 'New') == 'New':
                vals['name'] = self.env['ir.sequence'].next_by_code('otc.order') or 'OTC000'
            # Initialize remaining amount
            if 'remaining_amount' not in vals:
                vals['remaining_amount'] = vals.get('amount', 0)
        return super().create(vals_list)
    
    def action_publish(self):
        """Publish order to the order book"""
        for order in self:
            if order.status != 'draft':
                raise UserError("Only draft orders can be published.")
            
            # Validate KYC status
            kyc = self.env['web3.dex.kyc'].sudo().search([
                ('wallet_address', '=ilike', order.wallet_address),
                ('status', '=', 'approved')
            ], limit=1)
            
            if not kyc and not order.is_arbitrator:
                raise UserError("KYC approval required before trading. Please complete KYC verification.")
            
            order.write({
                'status': 'open',
                'remaining_amount': order.amount
            })
        return True
    
    def action_cancel(self):
        """Cancel an open order"""
        for order in self:
            if order.status not in ('draft', 'open', 'partial'):
                raise UserError("Cannot cancel this order.")
            order.write({'status': 'cancelled'})
        return True
    
    def action_match_order(self, counterparty_order):
        """Match this order with a counterparty order"""
        self.ensure_one()
        
        if self.order_type == counterparty_order.order_type:
            raise UserError("Cannot match orders of the same type.")
        
        # Determine amounts
        match_amount = min(self.remaining_amount, counterparty_order.remaining_amount)
        
        if match_amount <= 0:
            raise UserError("No amount available to match.")
        
        # Create trade record
        buy_order = self if self.order_type == 'buy' else counterparty_order
        sell_order = counterparty_order if self.order_type == 'buy' else self
        
        trade = self.env['otc.trade'].create({
            'buy_order_id': buy_order.id,
            'sell_order_id': sell_order.id,
            'order_id': self.id,
            'amount': match_amount,
            'price_usd': (buy_order.price_usd + sell_order.price_usd) / 2,  # Mid price
            'buyer_id': buy_order.user_id.id,
            'seller_id': sell_order.user_id.id,
            'buyer_wallet': buy_order.wallet_address,
            'seller_wallet': sell_order.wallet_address,
            'status': 'pending',
        })
        
        # Update remaining amounts
        self.remaining_amount -= match_amount
        counterparty_order.remaining_amount -= match_amount
        
        # Update order statuses
        for order in (self, counterparty_order):
            if order.remaining_amount <= 0:
                order.status = 'filled'
            elif order.remaining_amount < order.amount:
                order.status = 'partial'
        
        return trade
    
    @api.model
    def get_order_book(self, order_type=None, include_arbitrator=True):
        """Get open orders for the order book"""
        domain = [
            ('status', 'in', ['open', 'partial']),
            ('expiration_date', '>', fields.Datetime.now())
        ]
        
        if order_type:
            domain.append(('order_type', '=', order_type))
        
        if not include_arbitrator:
            domain.append(('is_arbitrator', '=', False))
        
        orders = self.search(domain, order='price_usd asc' if order_type == 'sell' else 'price_usd desc')
        
        return [{
            'id': o.id,
            'name': o.name,
            'order_type': o.order_type,
            'amount': o.remaining_amount,
            'price_usd': o.price_usd,
            'total_usd': o.remaining_amount * o.price_usd,
            'is_arbitrator': o.is_arbitrator,
            'wallet_address': o.wallet_address[:8] + '...' + o.wallet_address[-6:] if o.wallet_address else '',
            'expiration_date': o.expiration_date,
        } for o in orders]
