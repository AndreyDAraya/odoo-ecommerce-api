# -*- coding: utf-8 -*-
from odoo import models, fields, api, _
from odoo.exceptions import UserError, ValidationError
import json
import logging

_logger = logging.getLogger(__name__)


class Web3Contract(models.Model):
    _name = 'web3.contract'
    _description = 'Smart Contract'
    _order = 'create_date desc'

    name = fields.Char(
        string='Contract Name',
        required=True,
        help='Friendly name for this smart contract'
    )
    
    address = fields.Char(
        string='Contract Address',
        index=True,
        help='Deployed contract address (0x...)'
    )
    
    network_id = fields.Many2one(
        'web3.network',
        string='Network',
        required=True,
        ondelete='restrict'
    )
    
    contract_type = fields.Selection([
        ('erc20', 'ERC-20 Token'),
        ('erc721', 'ERC-721 NFT'),
        ('erc1155', 'ERC-1155 Multi-Token'),
        ('dex', 'DEX Contract'),
        ('staking', 'Staking Contract'),
        ('governance', 'Governance Contract'),
        ('custom', 'Custom Contract'),
    ], string='Contract Type', default='custom', required=True)
    
    state = fields.Selection([
        ('draft', 'Draft'),
        ('deploying', 'Deploying'),
        ('deployed', 'Deployed'),
        ('verified', 'Verified'),
        ('error', 'Error'),
    ], string='Status', default='draft', required=True, tracking=True)
    
    # Source Code
    source_code = fields.Text(
        string='Solidity Source Code',
        help='Smart contract source code in Solidity'
    )
    
    compiler_version = fields.Char(
        string='Compiler Version',
        help='Solidity compiler version (e.g., 0.8.20)'
    )
    
    # ABI and Bytecode
    abi = fields.Text(
        string='Contract ABI',
        required=True,
        help='Application Binary Interface (JSON format)'
    )
    
    bytecode = fields.Text(
        string='Bytecode',
        help='Compiled contract bytecode for deployment'
    )
    
    # Deployment Information
    deployed_by_wallet_id = fields.Many2one(
        'web3.wallet',
        string='Deployed By',
        ondelete='set null'
    )
    
    deployment_tx_hash = fields.Char(
        string='Deployment Transaction Hash',
        readonly=True
    )
    
    deployment_date = fields.Datetime(
        string='Deployment Date',
        readonly=True
    )
    
    deployment_gas_used = fields.Integer(
        string='Gas Used',
        readonly=True
    )
    
    deployment_cost = fields.Float(
        string='Deployment Cost',
        digits=(16, 8),
        readonly=True,
        help='Cost in native currency (ETH/AVAX)'
    )
    
    # Constructor Arguments
    constructor_args = fields.Text(
        string='Constructor Arguments',
        help='JSON array of constructor arguments'
    )
    
    # Contract Information
    description = fields.Text(
        string='Description'
    )
    
    verified_source_url = fields.Char(
        string='Verified Source URL',
        help='URL to verified contract on block explorer'
    )
    
    # Statistics
    interaction_count = fields.Integer(
        string='Interactions',
        compute='_compute_interaction_count',
        store=True
    )
    
    # Relations
    transaction_ids = fields.One2many(
        'web3.transaction',
        'contract_id',
        string='Transactions'
    )
    
    active = fields.Boolean(
        string='Active',
        default=True
    )
    
    notes = fields.Text(
        string='Notes'
    )
    
    @api.depends('transaction_ids')
    def _compute_interaction_count(self):
        for record in self:
            record.interaction_count = len(record.transaction_ids)
    
    @api.constrains('abi')
    def _check_abi_format(self):
        """Validate ABI is valid JSON"""
        for record in self:
            if not record.abi:
                continue
            
            try:
                json.loads(record.abi)
            except json.JSONDecodeError as e:
                raise ValidationError(_('Invalid ABI format. Must be valid JSON: %s') % str(e))
    
    @api.constrains('constructor_args')
    def _check_constructor_args_format(self):
        """Validate constructor arguments are valid JSON"""
        for record in self:
            if not record.constructor_args:
                continue
            
            try:
                json.loads(record.constructor_args)
            except json.JSONDecodeError as e:
                raise ValidationError(
                    _('Invalid constructor arguments format. Must be valid JSON: %s') % str(e)
                )
    
    def action_deploy_contract(self):
        """Open wizard to deploy the contract"""
        self.ensure_one()
        
        if self.state != 'draft':
            raise UserError(_('Only draft contracts can be deployed.'))
        
        if not self.bytecode:
            raise UserError(_('Bytecode is required for deployment.'))
        
        return {
            'type': 'ir.actions.act_window',
            'name': _('Deploy Contract'),
            'res_model': 'web3.deploy.contract.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_contract_id': self.id,
            }
        }
    
    def action_verify_contract(self):
        """Verify contract on block explorer"""
        self.ensure_one()
        
        if not self.address:
            raise UserError(_('Contract must be deployed before verification.'))
        
        # Open block explorer verification page
        if self.network_id.explorer_url:
            url = f"{self.network_id.explorer_url}/address/{self.address}#code"
            return {
                'type': 'ir.actions.act_url',
                'url': url,
                'target': 'new',
            }
        else:
            raise UserError(_('No block explorer URL configured for this network.'))
    
    def action_interact_with_contract(self):
        """Open wizard to interact with contract functions"""
        self.ensure_one()
        
        if not self.address:
            raise UserError(_('Contract must be deployed before interaction.'))
        
        return {
            'type': 'ir.actions.act_window',
            'name': _('Interact with Contract'),
            'res_model': 'web3.contract.interaction.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_contract_id': self.id,
            }
        }
    
    def get_contract_instance(self):
        """Return a Web3 contract instance"""
        self.ensure_one()
        
        if not self.address:
            raise UserError(_('Contract must be deployed to get an instance.'))
        
        try:
            from web3 import Web3
            
            w3 = self.network_id.get_web3_instance()
            
            # Parse ABI
            abi_json = json.loads(self.abi)
            
            # Get contract instance
            contract = w3.eth.contract(
                address=Web3.to_checksum_address(self.address),
                abi=abi_json
            )
            
            return contract
            
        except Exception as e:
            raise UserError(_('Error creating contract instance: %s') % str(e))
    
    def get_contract_functions(self):
        """Get list of contract functions from ABI"""
        self.ensure_one()
        
        try:
            abi_json = json.loads(self.abi)
            
            functions = []
            for item in abi_json:
                if item.get('type') == 'function':
                    functions.append({
                        'name': item.get('name'),
                        'inputs': item.get('inputs', []),
                        'outputs': item.get('outputs', []),
                        'stateMutability': item.get('stateMutability', 'nonpayable'),
                        'constant': item.get('stateMutability') in ['view', 'pure'],
                    })
            
            return functions
            
        except Exception as e:
            raise UserError(_('Error parsing contract ABI: %s') % str(e))
    
    def action_view_on_explorer(self):
        """Open contract on block explorer"""
        self.ensure_one()
        
        if not self.address:
            raise UserError(_('Contract must be deployed first.'))
        
        if not self.network_id.explorer_url:
            raise UserError(_('No block explorer URL configured for this network.'))
        
        url = f"{self.network_id.explorer_url}/address/{self.address}"
        
        return {
            'type': 'ir.actions.act_url',
            'url': url,
            'target': 'new',
        }
    
    def name_get(self):
        result = []
        for record in self:
            name = record.name
            if record.address:
                name += f" ({record.address[:6]}...{record.address[-4:]})"
            result.append((record.id, name))
        return result
