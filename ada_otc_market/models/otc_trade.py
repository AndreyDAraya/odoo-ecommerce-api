# -*- coding: utf-8 -*-
from odoo import models, fields, api
from odoo.exceptions import UserError


class OtcTrade(models.Model):
    _name = 'otc.trade'
    _description = 'OTC Trade Record'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'create_date desc'

    name = fields.Char(
        string='Reference',
        required=True,
        copy=False,
        readonly=True,
        default=lambda self: 'New'
    )
    
    # Related Orders
    buy_order_id = fields.Many2one(
        'otc.order',
        string='Buy Order',
        required=True,
        ondelete='restrict'
    )
    sell_order_id = fields.Many2one(
        'otc.order',
        string='Sell Order',
        required=True,
        ondelete='restrict'
    )
    order_id = fields.Many2one(
        'otc.order',
        string='Initiating Order',
        ondelete='set null',
        help="The order that initiated this trade"
    )
    
    # Trade Details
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
        tracking=True
    )
    total_usd = fields.Float(
        string='Total (USD)',
        compute='_compute_total_usd',
        store=True,
        digits=(16, 2)
    )
    
    # Participants
    buyer_id = fields.Many2one(
        'res.users',
        string='Buyer',
        required=True
    )
    seller_id = fields.Many2one(
        'res.users',
        string='Seller',
        required=True
    )
    buyer_wallet = fields.Char(string='Buyer Wallet', required=True)
    seller_wallet = fields.Char(string='Seller Wallet', required=True)
    
    # Status
    status = fields.Selection([
        ('pending', 'Pending'),
        ('payment_sent', 'Payment Sent'),
        ('tokens_sent', 'Tokens Sent'),
        ('completed', 'Completed'),
        ('disputed', 'Disputed'),
        ('cancelled', 'Cancelled'),
    ], string='Status', default='pending', tracking=True)
    
    # Transaction Details
    payment_tx_hash = fields.Char(
        string='Payment TX Hash',
        help="Transaction hash for the payment (USDC/USDT)"
    )
    token_tx_hash = fields.Char(
        string='Token TX Hash',
        help="Transaction hash for the SEM token transfer"
    )
    
    # Timestamps
    payment_date = fields.Datetime(string='Payment Date')
    token_transfer_date = fields.Datetime(string='Token Transfer Date')
    completed_date = fields.Datetime(string='Completed Date')
    
    # Notes
    notes = fields.Text(string='Notes')
    
    @api.depends('amount', 'price_usd')
    def _compute_total_usd(self):
        for trade in self:
            trade.total_usd = trade.amount * trade.price_usd
    
    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', 'New') == 'New':
                vals['name'] = self.env['ir.sequence'].next_by_code('otc.trade') or 'TRD000'
        return super().create(vals_list)
    
    def action_confirm_payment(self, tx_hash=None):
        """Buyer confirms payment has been sent"""
        for trade in self:
            if trade.status != 'pending':
                raise UserError("Trade is not in pending status.")
            
            trade.write({
                'status': 'payment_sent',
                'payment_tx_hash': tx_hash,
                'payment_date': fields.Datetime.now()
            })
        return True
    
    def action_confirm_tokens(self, tx_hash=None):
        """Seller confirms tokens have been sent"""
        for trade in self:
            if trade.status != 'payment_sent':
                raise UserError("Payment must be confirmed first.")
            
            trade.write({
                'status': 'tokens_sent',
                'token_tx_hash': tx_hash,
                'token_transfer_date': fields.Datetime.now()
            })
        return True
    
    def action_complete(self):
        """Mark trade as completed"""
        for trade in self:
            if trade.status not in ('payment_sent', 'tokens_sent'):
                raise UserError("Trade cannot be completed in current status.")
            
            trade.write({
                'status': 'completed',
                'completed_date': fields.Datetime.now()
            })
        return True
    
    def action_dispute(self):
        """Open a dispute for this trade"""
        for trade in self:
            if trade.status in ('completed', 'cancelled'):
                raise UserError("Cannot dispute a completed or cancelled trade.")
            
            trade.write({'status': 'disputed'})
            # Create activity for admin
            self.env['mail.activity'].create({
                'res_model_id': self.env['ir.model']._get('otc.trade').id,
                'res_id': trade.id,
                'activity_type_id': self.env.ref('mail.mail_activity_data_todo').id,
                'summary': f'Trade dispute: {trade.name}',
                'user_id': self.env.ref('base.user_admin').id,
            })
        return True
    
    def action_cancel(self):
        """Cancel the trade"""
        for trade in self:
            if trade.status == 'completed':
                raise UserError("Cannot cancel a completed trade.")
            
            trade.write({'status': 'cancelled'})
            
            # Restore order amounts
            if trade.buy_order_id.status != 'cancelled':
                trade.buy_order_id.remaining_amount += trade.amount
                if trade.buy_order_id.status == 'filled':
                    trade.buy_order_id.status = 'partial' if trade.buy_order_id.remaining_amount < trade.buy_order_id.amount else 'open'
            
            if trade.sell_order_id.status != 'cancelled':
                trade.sell_order_id.remaining_amount += trade.amount
                if trade.sell_order_id.status == 'filled':
                    trade.sell_order_id.status = 'partial' if trade.sell_order_id.remaining_amount < trade.sell_order_id.amount else 'open'
        
        return True
