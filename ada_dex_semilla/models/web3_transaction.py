# -*- coding: utf-8 -*-
from odoo import models, fields, api, _
from odoo.exceptions import UserError, ValidationError
import logging

_logger = logging.getLogger(__name__)


class Web3Transaction(models.Model):
    _name = 'web3.transaction'
    _description = 'Blockchain Transaction'
    _order = 'create_date desc'
    _rec_name = 'tx_hash'

    tx_hash = fields.Char(
        string='Transaction Hash',
        index=True,
        readonly=True,
        help='Unique transaction hash on the blockchain'
    )
    
    network_id = fields.Many2one(
        'web3.network',
        string='Network',
        required=True,
        ondelete='restrict'
    )
    
    from_wallet_id = fields.Many2one(
        'web3.wallet',
        string='From Wallet',
        ondelete='set null'
    )
    
    from_address = fields.Char(
        string='From Address',
        required=True
    )
    
    to_wallet_id = fields.Many2one(
        'web3.wallet',
        string='To Wallet',
        ondelete='set null'
    )
    
    to_address = fields.Char(
        string='To Address',
        required=True
    )
    
    amount = fields.Float(
        string='Amount',
        digits=(16, 8),
        help='Amount in native currency (ETH/AVAX)'
    )
    
    amount_usd = fields.Float(
        string='Amount (USD)',
        digits=(16, 2),
        compute='_compute_amount_usd',
        store=True
    )
    
    transaction_type = fields.Selection([
        ('transfer', 'Native Transfer'),
        ('token_transfer', 'Token Transfer'),
        ('contract_call', 'Contract Call'),
        ('contract_deploy', 'Contract Deployment'),
    ], string='Type', default='transfer', required=True)
    
    state = fields.Selection([
        ('draft', 'Draft'),
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('failed', 'Failed'),
    ], string='Status', default='draft', required=True, tracking=True)
    
    # Gas Information
    gas_limit = fields.Integer(
        string='Gas Limit'
    )
    
    gas_used = fields.Integer(
        string='Gas Used',
        readonly=True
    )
    
    gas_price = fields.Float(
        string='Gas Price (Gwei)',
        digits=(16, 2)
    )
    
    transaction_fee = fields.Float(
        string='Transaction Fee',
        digits=(16, 8),
        compute='_compute_transaction_fee',
        store=True,
        help='Total gas cost in native currency'
    )
    
    # Block Information
    block_number = fields.Integer(
        string='Block Number',
        readonly=True
    )
    
    block_timestamp = fields.Datetime(
        string='Block Timestamp',
        readonly=True
    )
    
    confirmations = fields.Integer(
        string='Confirmations',
        readonly=True
    )
    
    # Contract Interaction
    contract_id = fields.Many2one(
        'web3.contract',
        string='Contract',
        ondelete='set null'
    )
    
    function_name = fields.Char(
        string='Function Name',
        help='Contract function called'
    )
    
    function_params = fields.Text(
        string='Function Parameters',
        help='JSON encoded function parameters'
    )
    
    # Token Transfer
    token_id = fields.Many2one(
        'web3.token',
        string='Token',
        ondelete='set null'
    )
    
    token_amount = fields.Float(
        string='Token Amount',
        digits=(16, 8)
    )
    
    # Additional Data
    input_data = fields.Text(
        string='Input Data',
        help='Transaction input data (hex)'
    )
    
    nonce = fields.Integer(
        string='Nonce'
    )
    
    error_message = fields.Text(
        string='Error Message',
        readonly=True
    )
    
    notes = fields.Text(
        string='Notes'
    )
    
    user_id = fields.Many2one(
        'res.users',
        string='Created By',
        default=lambda self: self.env.user,
        readonly=True
    )
    
    @api.depends('amount', 'network_id')
    def _compute_amount_usd(self):
        # TODO: Implement real-time price conversion
        for record in self:
            record.amount_usd = record.amount * 2000  # Dummy conversion
    
    @api.depends('gas_used', 'gas_price')
    def _compute_transaction_fee(self):
        for record in self:
            if record.gas_used and record.gas_price:
                # Convert Gwei to ETH/AVAX
                record.transaction_fee = (record.gas_used * record.gas_price) / 1e9
            else:
                record.transaction_fee = 0.0
    
    def action_check_status(self):
        """Check transaction status on blockchain"""
        self.ensure_one()
        
        if not self.tx_hash:
            raise UserError(_('No transaction hash available.'))
        
        try:
            w3 = self.network_id.get_web3_instance()
            
            # Get transaction receipt
            receipt = w3.eth.get_transaction_receipt(self.tx_hash)
            
            # Update transaction details
            vals = {
                'block_number': receipt['blockNumber'],
                'gas_used': receipt['gasUsed'],
                'state': 'confirmed' if receipt['status'] == 1 else 'failed',
            }
            
            # Get block timestamp
            block = w3.eth.get_block(receipt['blockNumber'])
            vals['block_timestamp'] = fields.Datetime.from_string(
                fields.Datetime.to_string(
                    fields.Datetime.from_timestamp(block['timestamp'])
                )
            )
            
            # Calculate confirmations
            latest_block = w3.eth.block_number
            vals['confirmations'] = latest_block - receipt['blockNumber']
            
            self.write(vals)
            
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': _('Transaction Status Updated'),
                    'message': _('Status: %s\nConfirmations: %s') % 
                              (vals['state'].title(), vals['confirmations']),
                    'type': 'success' if vals['state'] == 'confirmed' else 'warning',
                    'sticky': False,
                }
            }
            
        except Exception as e:
            _logger.error('Error checking transaction status: %s', str(e))
            raise UserError(_('Failed to check transaction status: %s') % str(e))
    
    def action_view_on_explorer(self):
        """Open transaction on block explorer"""
        self.ensure_one()
        
        if not self.tx_hash:
            raise UserError(_('No transaction hash available.'))
        
        if not self.network_id.explorer_url:
            raise UserError(_('No block explorer URL configured for this network.'))
        
        url = f"{self.network_id.explorer_url}/tx/{self.tx_hash}"
        
        return {
            'type': 'ir.actions.act_url',
            'url': url,
            'target': 'new',
        }
    
    def name_get(self):
        result = []
        for record in self:
            if record.tx_hash:
                name = f"{record.tx_hash[:10]}...{record.tx_hash[-8:]}"
            else:
                name = _('Draft Transaction')
            result.append((record.id, name))
        return result
