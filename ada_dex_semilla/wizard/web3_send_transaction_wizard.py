# -*- coding: utf-8 -*-
from odoo import models, fields, api, _
from odoo.exceptions import UserError, ValidationError


class Web3SendTransactionWizard(models.TransientModel):
    _name = 'web3.send.transaction.wizard'
    _description = 'Send Web3 Transaction Wizard'

    from_wallet_id = fields.Many2one(
        'web3.wallet',
        string='From Wallet',
        required=True,
        ondelete='cascade'
    )
    
    network_id = fields.Many2one(
        'web3.network',
        string='Network',
        related='from_wallet_id.network_id',
        readonly=True
    )
    
    to_address = fields.Char(
        string='To Address',
        required=True,
        help='Recipient wallet address'
    )
    
    amount = fields.Float(
        string='Amount',
        required=True,
        digits=(16, 8),
        help='Amount to send in native currency'
    )
    
    gas_limit = fields.Integer(
        string='Gas Limit',
        default=21000,
        help='Maximum gas to use for transaction'
    )
    
    gas_price = fields.Float(
        string='Gas Price (Gwei)',
        digits=(16, 2),
        help='Gas price in Gwei (leave empty for automatic)'
    )
    
    estimated_fee = fields.Float(
        string='Estimated Fee',
        compute='_compute_estimated_fee',
        digits=(16, 8)
    )
    
    notes = fields.Text(
        string='Notes'
    )
    
    @api.depends('gas_limit', 'gas_price')
    def _compute_estimated_fee(self):
        for record in self:
            if record.gas_limit and record.gas_price:
                record.estimated_fee = (record.gas_limit * record.gas_price) / 1e9
            else:
                record.estimated_fee = 0.0
    
    def action_send_transaction(self):
        """Send the transaction via MetaMask"""
        self.ensure_one()
        
        # Create transaction record
        transaction = self.env['web3.transaction'].create({
            'from_wallet_id': self.from_wallet_id.id,
            'from_address': self.from_wallet_id.address,
            'to_address': self.to_address,
            'amount': self.amount,
            'network_id': self.network_id.id,
            'transaction_type': 'transfer',
            'gas_limit': self.gas_limit,
            'gas_price': self.gas_price,
            'state': 'draft',
            'notes': self.notes,
        })
        
        # Return action to open transaction
        return {
            'type': 'ir.actions.act_window',
            'name': _('Transaction'),
            'res_model': 'web3.transaction',
            'res_id': transaction.id,
            'view_mode': 'form',
            'target': 'current',
        }
