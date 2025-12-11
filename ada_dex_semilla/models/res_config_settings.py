# -*- coding: utf-8 -*-
from odoo import models, fields, api

class ResConfigSettings(models.TransientModel):
    _inherit = 'res.config.settings'

    web3_dex_contract_address = fields.Char(string='Contract Address', config_parameter='web3.dex.contract_address')
    web3_dex_chain_id = fields.Integer(string='Chain ID', config_parameter='web3.dex.chain_id')
    web3_dex_rpc_url = fields.Char(string='RPC URL', config_parameter='web3.dex.rpc_url')
    web3_dex_chain_name = fields.Char(string='Chain Name', config_parameter='web3.dex.chain_name')
    web3_dex_block_explorer = fields.Char(string='Block Explorer URL', config_parameter='web3.dex.block_explorer')
