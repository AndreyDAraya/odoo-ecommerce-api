# -*- coding: utf-8 -*-
from odoo import models, fields, api, _
from odoo.exceptions import UserError, ValidationError
import logging

_logger = logging.getLogger(__name__)


class Web3Network(models.Model):
    _name = 'web3.network'
    _description = 'Blockchain Network Configuration'
    _order = 'sequence, name'

    name = fields.Char(
        string='Network Name',
        required=True,
        help='Name of the blockchain network (e.g., Ethereum Mainnet, Avalanche C-Chain)'
    )
    
    chain_id = fields.Integer(
        string='Chain ID',
        required=True,
        help='Unique identifier for the blockchain network'
    )
    
    network_type = fields.Selection([
        ('ethereum', 'Ethereum'),
        ('avalanche', 'Avalanche'),
        ('polygon', 'Polygon'),
        ('bsc', 'Binance Smart Chain'),
        ('custom', 'Custom EVM'),
    ], string='Network Type', required=True, default='ethereum')
    
    environment = fields.Selection([
        ('mainnet', 'Mainnet'),
        ('testnet', 'Testnet'),
    ], string='Environment', required=True, default='testnet')
    
    rpc_url = fields.Char(
        string='RPC URL',
        required=True,
        help='HTTP RPC endpoint URL (e.g., https://api.avax.network/ext/bc/C/rpc)'
    )
    
    wss_url = fields.Char(
        string='WebSocket URL',
        help='WebSocket endpoint for real-time events (optional)'
    )
    
    explorer_url = fields.Char(
        string='Block Explorer URL',
        help='URL for blockchain explorer (e.g., https://snowtrace.io)'
    )
    
    native_currency_name = fields.Char(
        string='Native Currency',
        required=True,
        default='ETH',
        help='Native currency symbol (ETH, AVAX, etc.)'
    )
    
    native_currency_symbol = fields.Char(
        string='Currency Symbol',
        required=True,
        default='ETH'
    )
    
    native_currency_decimals = fields.Integer(
        string='Decimals',
        required=True,
        default=18
    )
    
    active = fields.Boolean(
        string='Active',
        default=True,
        help='Whether this network is available for use'
    )
    
    is_default = fields.Boolean(
        string='Default Network',
        help='Use this network by default'
    )
    
    sequence = fields.Integer(
        string='Sequence',
        default=10,
        help='Display order'
    )
    
    description = fields.Text(
        string='Description',
        help='Additional information about this network'
    )
    
    # Statistics
    wallet_count = fields.Integer(
        string='Connected Wallets',
        compute='_compute_wallet_count',
        store=True
    )
    
    transaction_count = fields.Integer(
        string='Total Transactions',
        compute='_compute_transaction_count',
        store=True
    )
    
    # Relations
    wallet_ids = fields.One2many(
        'web3.wallet',
        'network_id',
        string='Wallets'
    )
    
    transaction_ids = fields.One2many(
        'web3.transaction',
        'network_id',
        string='Transactions'
    )
    
    contract_ids = fields.One2many(
        'web3.contract',
        'network_id',
        string='Smart Contracts'
    )
    
    @api.depends('wallet_ids')
    def _compute_wallet_count(self):
        for record in self:
            record.wallet_count = len(record.wallet_ids)
    
    @api.depends('transaction_ids')
    def _compute_transaction_count(self):
        for record in self:
            record.transaction_count = len(record.transaction_ids)
    
    @api.constrains('chain_id')
    def _check_chain_id(self):
        for record in self:
            if record.chain_id <= 0:
                raise ValidationError(_('Chain ID must be a positive integer.'))
            
            # Check for duplicate chain_id
            duplicate = self.search([
                ('chain_id', '=', record.chain_id),
                ('id', '!=', record.id)
            ], limit=1)
            if duplicate:
                raise ValidationError(
                    _('A network with Chain ID %s already exists: %s') % 
                    (record.chain_id, duplicate.name)
                )
    
    @api.constrains('is_default')
    def _check_single_default(self):
        for record in self:
            if record.is_default:
                other_defaults = self.search([
                    ('is_default', '=', True),
                    ('id', '!=', record.id)
                ])
                if other_defaults:
                    other_defaults.write({'is_default': False})
    
    def action_test_connection(self):
        """Test connection to the RPC endpoint"""
        self.ensure_one()
        try:
            from web3 import Web3
            
            w3 = Web3(Web3.HTTPProvider(self.rpc_url))
            
            if not w3.is_connected():
                raise UserError(_('Failed to connect to RPC endpoint: %s') % self.rpc_url)
            
            # Get chain ID from network
            network_chain_id = w3.eth.chain_id
            
            if network_chain_id != self.chain_id:
                raise UserError(
                    _('Chain ID mismatch! Expected: %s, Got: %s') % 
                    (self.chain_id, network_chain_id)
                )
            
            # Get latest block
            latest_block = w3.eth.block_number
            
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': _('Connection Successful'),
                    'message': _('Connected to %s (Chain ID: %s)\nLatest Block: %s') % 
                              (self.name, network_chain_id, latest_block),
                    'type': 'success',
                    'sticky': False,
                }
            }
            
        except ImportError:
            raise UserError(
                _('Web3 library not installed. Please install it using: pip install web3')
            )
        except Exception as e:
            raise UserError(_('Connection failed: %s') % str(e))
    
    def get_web3_instance(self):
        """Return a Web3 instance for this network"""
        self.ensure_one()
        try:
            from web3 import Web3
            
            w3 = Web3(Web3.HTTPProvider(self.rpc_url))
            
            if not w3.is_connected():
                raise UserError(_('Cannot connect to network: %s') % self.name)
            
            return w3
            
        except ImportError:
            raise UserError(
                _('Web3 library not installed. Please install it using: pip install web3')
            )
        except Exception as e:
            raise UserError(_('Error creating Web3 instance: %s') % str(e))
    
    def name_get(self):
        result = []
        for record in self:
            name = f"{record.name} ({record.native_currency_symbol})"
            if record.environment == 'testnet':
                name += " [TESTNET]"
            result.append((record.id, name))
        return result
