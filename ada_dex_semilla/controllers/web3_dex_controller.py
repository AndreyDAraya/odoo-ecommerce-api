# -*- coding: utf-8 -*-
from odoo import http
from odoo.http import request
import json

class Web3DexController(http.Controller):

    @http.route('/my/dex', type='http', auth='user', website=True)
    def web3_dex_dashboard(self, **kw):
        """Render the DEX dashboard."""
        return request.render('ada_dex_semilla.web3_dex_dashboard_template', {
            'user': request.env.user,
        })
    
    @http.route('/my/dex/config', type='json', auth='user')
    def get_dex_config(self):
        """Return contract config and ABI for the frontend."""
        # TODO: In a real app, fetch these from a settings model or environment variables
        # For now, we hardcode the Fuji Testnet address as in the NextJS app
        
        # CONTRACT ADDRESS from NextJS env (Production)
        contract_address = "0xe7B71093A3100C2A868A8E558683D1Eca291649E" 
        
        # Minimal ABI for the features we need
        # We include: public vars, buyTokens, claimRewards, etc.
        abi = [
            # Read Functions
            "function getAvaxPrice() view returns (uint256)",
            "function getCurrentPrice() view returns (uint256)",
            "function totalSupply() view returns (uint256)",
            "function balanceOf(address account) view returns (uint256)",
            "function hasCompletedKYC(address user) view returns (bool)",
            "function currentStage() view returns (uint8)",
            "function STAGE_2_MAX_TOKENS() view returns (uint256)",
            "function STAGE_3_MAX_TOKENS() view returns (uint256)",
            "function STAGE_4_MAX_TOKENS() view returns (uint256)",
            "function earned(address rewardToken, address account) view returns (uint256)",
            "function getRewardTokens() view returns (address[])",
            
            # Write Functions
            "function buyTokens() payable",
            "function buyTokensWithStableCoin(address token, uint256 amount)",
            "function claimRewards(address rewardToken)",
            
            # ERC20 Standard (for Stablecoins)
            "function approve(address spender, uint256 amount) returns (bool)",
            "function allowance(address owner, address spender) view returns (uint256)",
            
            # Events
            "event TokensMinted(address indexed buyerOrRecipient, uint256 amount, uint256 valuePaid)"
        ]
        
        return {
            'chainId': 43114, # Avalanche Mainnet
            'chainName': 'Avalanche C-Chain',
            'rpcUrl': 'https://api.avax.network/ext/bc/C/rpc',
            'contractAddress': contract_address,
            'abi': abi,
            'erc20Abi': [
                "function approve(address spender, uint256 amount) returns (bool)",
                "function allowance(address owner, address spender) view returns (uint256)",
                "function balanceOf(address account) view returns (uint256)",
                "function decimals() view returns (uint8)",
                "function symbol() view returns (string)"
            ],
            # Stablecoins for Mainnet (from Production Env)
            'usdcAddress': "0xB97EF9Ef8734C71904D8002F8b6Bc66Dd9c48a6E",
            'usdtAddress': "0x9702230A8Ea53601f5cD2dc00fDBc13d4dF4A8c7"
        }

    @http.route('/my/dex/transaction/save', type='json', auth='user')
    def save_transaction(self, tx_hash, amount_in, currency_in, amount_out=0, transaction_type='buy'):
        """Save a confirmed transaction to the backend history."""
        try:
            # Check if tx already exists to avoid duplicates
            existing = request.env['web3.dex.transaction'].sudo().search([('tx_hash', '=', tx_hash)], limit=1)
            if existing:
                return {'status': 'exists', 'id': existing.id}
            
            # Create new transaction record
            tx = request.env['web3.dex.transaction'].sudo().create({
                'user_id': request.env.user.id,
                'tx_hash': tx_hash,
                'transaction_type': transaction_type,
                'amount_in': float(amount_in),
                'currency_in': currency_in,
                'amount_out': float(amount_out),
                'status': 'confirmed' # We assume frontend only calls this after wait()
            })
            
            return {'status': 'success', 'id': tx.id}
        except Exception as e:
            return {'status': 'error', 'message': str(e)}

    # =========================================================
    # KYC MANAGEMENT ROUTES
    # =========================================================

    @http.route('/my/dex/admin/kyc', type='http', auth='user', website=True)
    def web3_dex_kyc_admin_ui(self, address=None, action=None, id=None):
        """Render the KYC Signing Interface for Admins."""
        if not request.env.user.has_group('base.group_system'):
            return request.redirect('/web/login')
            
        return request.render('ada_dex_semilla.dex_kyc_admin_template', {
            'target_address': address,
            'target_action': action, # 'approve' or 'revoke'
            'kyc_id': id,
        })

    @http.route('/my/dex/kyc/update', type='json', auth='user')
    def update_kyc_status(self, kyc_id, status, tx_hash):
        """Update backend status after successful chain transaction."""
        if not request.env.user.has_group('base.group_system'):
            return {'status': 'error', 'message': 'Unauthorized'}
            
        try:
            success = request.env['web3.dex.kyc'].sudo().update_status_from_tx(kyc_id, status, tx_hash)
            return {'status': 'success' if success else 'error'}
        except Exception as e:
            return {'status': 'error', 'message': str(e)}
