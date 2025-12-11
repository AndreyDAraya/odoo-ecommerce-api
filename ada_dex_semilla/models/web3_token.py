# -*- coding: utf-8 -*-
from odoo import models, fields, api, _
from odoo.exceptions import UserError, ValidationError
import logging

_logger = logging.getLogger(__name__)


class Web3Token(models.Model):
    _name = 'web3.token'
    _description = 'ERC-20 Token'
    _order = 'name'

    name = fields.Char(
        string='Token Name',
        required=True,
        help='Full token name (e.g., Tether USD)'
    )
    
    symbol = fields.Char(
        string='Symbol',
        required=True,
        help='Token symbol (e.g., USDT)'
    )
    
    contract_address = fields.Char(
        string='Contract Address',
        required=True,
        index=True,
        help='Token contract address'
    )
    
    network_id = fields.Many2one(
        'web3.network',
        string='Network',
        required=True,
        ondelete='restrict'
    )
    
    decimals = fields.Integer(
        string='Decimals',
        default=18,
        required=True,
        help='Number of decimal places'
    )
    
    total_supply = fields.Float(
        string='Total Supply',
        digits=(20, 0),
        help='Total token supply'
    )
    
    token_type = fields.Selection([
        ('erc20', 'ERC-20'),
        ('erc721', 'ERC-721 (NFT)'),
        ('erc1155', 'ERC-1155'),
    ], string='Token Type', default='erc20', required=True)
    
    logo_url = fields.Char(
        string='Logo URL',
        help='URL to token logo image'
    )
    
    website = fields.Char(
        string='Website'
    )
    
    description = fields.Text(
        string='Description'
    )
    
    # Price Information
    price_usd = fields.Float(
        string='Price (USD)',
        digits=(16, 8)
    )
    
    price_change_24h = fields.Float(
        string='24h Change (%)',
        digits=(8, 2)
    )
    
    market_cap = fields.Float(
        string='Market Cap',
        digits=(20, 2)
    )
    
    last_price_update = fields.Datetime(
        string='Last Price Update'
    )
    
    # Verification
    is_verified = fields.Boolean(
        string='Verified',
        default=False,
        help='Whether this token is verified/trusted'
    )
    
    active = fields.Boolean(
        string='Active',
        default=True
    )
    
    notes = fields.Text(
        string='Notes'
    )
    
    @api.constrains('decimals')
    def _check_decimals(self):
        for record in self:
            if record.decimals < 0 or record.decimals > 18:
                raise ValidationError(_('Decimals must be between 0 and 18.'))
    
    def action_fetch_token_info(self):
        """Fetch token information from contract"""
        self.ensure_one()
        
        try:
            from web3 import Web3
            
            w3 = self.network_id.get_web3_instance()
            
            # ERC-20 ABI (minimal)
            erc20_abi = [
                {
                    "constant": True,
                    "inputs": [],
                    "name": "name",
                    "outputs": [{"name": "", "type": "string"}],
                    "type": "function"
                },
                {
                    "constant": True,
                    "inputs": [],
                    "name": "symbol",
                    "outputs": [{"name": "", "type": "string"}],
                    "type": "function"
                },
                {
                    "constant": True,
                    "inputs": [],
                    "name": "decimals",
                    "outputs": [{"name": "", "type": "uint8"}],
                    "type": "function"
                },
                {
                    "constant": True,
                    "inputs": [],
                    "name": "totalSupply",
                    "outputs": [{"name": "", "type": "uint256"}],
                    "type": "function"
                }
            ]
            
            # Get contract instance
            contract = w3.eth.contract(
                address=Web3.to_checksum_address(self.contract_address),
                abi=erc20_abi
            )
            
            # Fetch token info
            vals = {}
            
            try:
                vals['name'] = contract.functions.name().call()
            except:
                _logger.warning('Could not fetch token name')
            
            try:
                vals['symbol'] = contract.functions.symbol().call()
            except:
                _logger.warning('Could not fetch token symbol')
            
            try:
                vals['decimals'] = contract.functions.decimals().call()
            except:
                _logger.warning('Could not fetch token decimals')
            
            try:
                total_supply = contract.functions.totalSupply().call()
                vals['total_supply'] = total_supply / (10 ** self.decimals)
            except:
                _logger.warning('Could not fetch token total supply')
            
            if vals:
                self.write(vals)
                
                return {
                    'type': 'ir.actions.client',
                    'tag': 'display_notification',
                    'params': {
                        'title': _('Token Info Updated'),
                        'message': _('Successfully fetched token information from contract'),
                        'type': 'success',
                        'sticky': False,
                    }
                }
            else:
                raise UserError(_('Could not fetch any token information'))
            
        except Exception as e:
            raise UserError(_('Failed to fetch token info: %s') % str(e))
    
    def action_update_price(self):
        """Update token price from external API"""
        self.ensure_one()
        
        # TODO: Implement integration with CoinGecko or similar API
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': _('Price Update'),
                'message': _('Price update feature coming soon. Integrate with CoinGecko API.'),
                'type': 'info',
                'sticky': False,
            }
        }
    
    def name_get(self):
        result = []
        for record in self:
            name = f"{record.name} ({record.symbol})"
            result.append((record.id, name))
        return result
