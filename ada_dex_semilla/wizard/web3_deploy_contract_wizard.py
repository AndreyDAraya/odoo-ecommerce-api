# -*- coding: utf-8 -*-
from odoo import models, fields, api, _


class Web3DeployContractWizard(models.TransientModel):
    _name = 'web3.deploy.contract.wizard'
    _description = 'Deploy Smart Contract Wizard'

    contract_id = fields.Many2one(
        'web3.contract',
        string='Contract',
        required=True,
        ondelete='cascade'
    )
    
    wallet_id = fields.Many2one(
        'web3.wallet',
        string='Deploy From Wallet',
        required=True,
        domain="[('network_id', '=', network_id)]"
    )
    
    network_id = fields.Many2one(
        'web3.network',
        string='Network',
        related='contract_id.network_id',
        readonly=True
    )
    
    gas_limit = fields.Integer(
        string='Gas Limit',
        default=3000000,
        help='Maximum gas for deployment'
    )
    
    gas_price = fields.Float(
        string='Gas Price (Gwei)',
        digits=(16, 2)
    )
    
    def action_deploy(self):
        """Deploy the contract"""
        self.ensure_one()
        
        # Update contract with deployment info
        self.contract_id.write({
            'deployed_by_wallet_id': self.wallet_id.id,
            'state': 'deploying',
        })
        
        # Return to contract form
        return {
            'type': 'ir.actions.act_window',
            'name': _('Smart Contract'),
            'res_model': 'web3.contract',
            'res_id': self.contract_id.id,
            'view_mode': 'form',
            'target': 'current',
        }
