# -*- coding: utf-8 -*-
from odoo import models, fields, api, _
from odoo.exceptions import UserError, ValidationError
import logging
import re

_logger = logging.getLogger(__name__)


class Web3Wallet(models.Model):
    _name = 'web3.wallet'
    _description = 'Web3 Wallet'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'create_date desc'

    name = fields.Char(
        string='Wallet Name',
        required=True,
        help='Friendly name for this wallet'
    )
    
    address = fields.Char(
        string='Wallet Address',
        required=True,
        index=True,
        help='Ethereum-compatible wallet address (0x...)'
    )
    
    network_id = fields.Many2one(
        'web3.network',
        string='Network',
        required=True,
        ondelete='restrict',
        help='Blockchain network this wallet is connected to'
    )
    
    wallet_type = fields.Selection([
        ('metamask', 'MetaMask'),
        ('walletconnect', 'WalletConnect'),
        ('coinbase', 'Coinbase Wallet'),
        ('trust', 'Trust Wallet'),
        ('other', 'Other'),
    ], string='Wallet Type', default='metamask', required=True)
    
    user_id = fields.Many2one(
        'res.users',
        string='User',
        default=lambda self: self.env.user,
        required=True,
        ondelete='cascade',
        help='Odoo user who owns this wallet'
    )
    
    partner_id = fields.Many2one(
        'res.partner',
        string='Partner',
        related='user_id.partner_id',
        store=True,
        readonly=True
    )
    
    active = fields.Boolean(
        string='Active',
        default=True
    )
    
    is_verified = fields.Boolean(
        string='Verified',
        default=False,
        help='Whether the wallet ownership has been verified via signature'
    )
    
    verification_message = fields.Char(
        string='Verification Message',
        readonly=True
    )
    
    verification_signature = fields.Text(
        string='Verification Signature',
        readonly=True
    )
    
    verification_date = fields.Datetime(
        string='Verification Date',
        readonly=True
    )
    
    # Balance Information
    balance = fields.Float(
        string='Balance',
        digits=(16, 8),
        help='Native currency balance (ETH, AVAX, etc.)'
    )
    
    balance_usd = fields.Float(
        string='Balance (USD)',
        digits=(16, 2),
        compute='_compute_balance_usd',
        store=True
    )
    
    last_balance_update = fields.Datetime(
        string='Last Balance Update',
        readonly=True
    )
    
    # Statistics
    transaction_count = fields.Integer(
        string='Transactions',
        compute='_compute_transaction_count',
        store=True
    )
    
    total_sent = fields.Float(
        string='Total Sent',
        digits=(16, 8),
        compute='_compute_transaction_stats',
        store=True
    )
    
    total_received = fields.Float(
        string='Total Received',
        digits=(16, 8),
        compute='_compute_transaction_stats',
        store=True
    )
    
    # Relations
    transaction_from_ids = fields.One2many(
        'web3.transaction',
        'from_wallet_id',
        string='Sent Transactions'
    )
    
    transaction_to_ids = fields.One2many(
        'web3.transaction',
        'to_wallet_id',
        string='Received Transactions'
    )
    
    notes = fields.Text(
        string='Notes'
    )
    
    @api.depends('balance', 'network_id')
    def _compute_balance_usd(self):
        # TODO: Implement real-time price conversion
        for record in self:
            # Placeholder: You would integrate with a price API here
            record.balance_usd = record.balance * 2000  # Dummy conversion rate
    
    @api.depends('transaction_from_ids', 'transaction_to_ids')
    def _compute_transaction_count(self):
        for record in self:
            record.transaction_count = len(record.transaction_from_ids) + len(record.transaction_to_ids)
    
    @api.depends('transaction_from_ids', 'transaction_to_ids')
    def _compute_transaction_stats(self):
        for record in self:
            sent_txs = record.transaction_from_ids.filtered(
                lambda t: t.state == 'confirmed'
            )
            received_txs = record.transaction_to_ids.filtered(
                lambda t: t.state == 'confirmed'
            )
            
            record.total_sent = sum(sent_txs.mapped('amount'))
            record.total_received = sum(received_txs.mapped('amount'))
    
    @api.constrains('address')
    def _check_address_format(self):
        """Validate Ethereum address format"""
        for record in self:
            if not record.address:
                continue
            
            # Check if address starts with 0x and is 42 characters long
            if not re.match(r'^0x[a-fA-F0-9]{40}$', record.address):
                raise ValidationError(
                    _('Invalid Ethereum address format. Address must start with 0x and be 42 characters long.')
                )
            
            # Convert to checksum address
            try:
                from web3 import Web3
                record.address = Web3.to_checksum_address(record.address)
            except ImportError:
                _logger.warning('Web3 library not available for address checksum validation')
            except Exception as e:
                raise ValidationError(_('Invalid Ethereum address: %s') % str(e))
    
    @api.constrains('address', 'network_id', 'user_id')
    def _check_unique_wallet(self):
        """Ensure one wallet per address per network per user"""
        for record in self:
            duplicate = self.search([
                ('address', '=', record.address),
                ('network_id', '=', record.network_id.id),
                ('user_id', '=', record.user_id.id),
                ('id', '!=', record.id)
            ], limit=1)
            
            if duplicate:
                raise ValidationError(
                    _('This wallet address is already registered for this network and user.')
                )
    
    def action_update_balance(self):
        """Fetch current balance from blockchain"""
        self.ensure_one()
        
        try:
            from web3 import Web3
            w3 = self.network_id.get_web3_instance()
            
            # Convert address to checksum format
            checksum_address = Web3.to_checksum_address(self.address)
            
            # Get balance in Wei
            balance_wei = w3.eth.get_balance(checksum_address)
            
            # Convert to Ether/AVAX
            balance_eth = w3.from_wei(balance_wei, 'ether')
            
            self.write({
                'balance': float(balance_eth),
                'last_balance_update': fields.Datetime.now()
            })
            
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': _('Balance Updated'),
                    'message': _('Current balance: %s %s') % 
                              (balance_eth, self.network_id.native_currency_symbol),
                    'type': 'success',
                    'sticky': False,
                }
            }
            
        except Exception as e:
            raise UserError(_('Failed to update balance: %s') % str(e))
    
    def action_verify_ownership(self):
        """Open wizard to verify wallet ownership via signature"""
        self.ensure_one()
        
        return {
            'type': 'ir.actions.act_window',
            'name': _('Verify Wallet Ownership'),
            'res_model': 'web3.verify.wallet.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_wallet_id': self.id,
            }
        }
    
    def action_view_transactions(self):
        """View all transactions for this wallet"""
        self.ensure_one()
        
        return {
            'type': 'ir.actions.act_window',
            'name': _('Transactions'),
            'res_model': 'web3.transaction',
            'view_mode': 'tree,form',
            'domain': [
                '|',
                ('from_wallet_id', '=', self.id),
                ('to_wallet_id', '=', self.id)
            ],
            'context': {
                'default_from_wallet_id': self.id,
                'default_network_id': self.network_id.id,
            }
        }
    
    def action_send_transaction(self):
        """Open wizard to send a transaction"""
        self.ensure_one()
        
        return {
            'type': 'ir.actions.act_window',
            'name': _('Send Transaction'),
            'res_model': 'web3.send.transaction.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_from_wallet_id': self.id,
                'default_network_id': self.network_id.id,
            }
        }
    
    def name_get(self):
        result = []
        for record in self:
            name = f"{record.name} ({record.address[:6]}...{record.address[-4:]})"
            result.append((record.id, name))
        return result
    
    @api.model
    def create(self, vals):
        """Override create to log wallet creation"""
        wallet = super(Web3Wallet, self).create(vals)
        
        _logger.info(
            'New wallet created: %s (%s) on network %s by user %s',
            wallet.name,
            wallet.address,
            wallet.network_id.name,
            wallet.user_id.name
        )
        
        return wallet
