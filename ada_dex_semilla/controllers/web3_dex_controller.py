from odoo import http
from odoo.http import request
from odoo.addons.portal.controllers.portal import CustomerPortal
import json

class DexCustomerPortal(CustomerPortal):
    
    def _prepare_home_portal_values(self, counters):
        values = super()._prepare_home_portal_values(counters)
        # We don't have a counter for DEX yet, but we follow the KYC pattern
        return values

class Web3DexController(http.Controller):

    @http.route('/my/dex', type='http', auth='user', website=True)
    def web3_dex_dashboard(self, **kw):
        """Render the DEX dashboard."""
        return request.render('ada_dex_semilla.web3_dex_dashboard_template', {
            'user': request.env.user,
            'page_name': 'dex_dashboard',
        })
    
    @http.route('/my/dex/config', type='json', auth='user')
    def get_dex_config(self):
        """Return contract config and ABI for the frontend."""
        # Fetch config from System Parameters (with sudo for read access)
        params = request.env['ir.config_parameter'].sudo()
        
        contract_address = params.get_param('web3.dex.contract_address', '0xEcDE6fb8e22d66F521F1AE44D4F16406567CbDC9')
        chain_id = int(params.get_param('web3.dex.chain_id', 43113))
        chain_name = params.get_param('web3.dex.chain_name', 'Avalanche Fuji Testnet')
        rpc_url = params.get_param('web3.dex.rpc_url', 'https://api.avax-test.network/ext/bc/C/rpc')
        block_explorer = params.get_param('web3.dex.block_explorer', 'https://testnet.snowtrace.io')
        # WalletConnect Project ID config
        wc_project_id = params.get_param('web3.dex.wc_project_id', '4de303dbbf5c8cc5bc79470d73eb2950')
        
        # Minimal ABI for the features we need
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
            "function mint(address to, uint256 amount)",
            
            # ERC20 Standard (for Stablecoins)
            "function approve(address spender, uint256 amount) returns (bool)",
            "function allowance(address owner, address spender) view returns (uint256)",
            
            # Events
            "event TokensMinted(address indexed buyerOrRecipient, uint256 amount, uint256 valuePaid)"
        ]
        
        return {
            'chainId': chain_id,
            'chainName': chain_name,
            'rpcUrl': rpc_url,
            'rpcUrl': rpc_url,
            'contractAddress': contract_address,
            'blockExplorer': block_explorer,
            'abi': abi,
            'erc20Abi': [
                "function approve(address spender, uint256 amount) returns (bool)",
                "function allowance(address owner, address spender) view returns (uint256)",
                "function balanceOf(address account) view returns (uint256)",
                "function decimals() view returns (uint8)",
                "function symbol() view returns (string)"
            ],
            # Stablecoins (Note: These might also need config if they differ per testnet)
            # For now keeping Mainnet addresses or maybe we should null them for Testnet?
            # Let's keep them hardcoded for now or make them configurable later if requested.
            'usdcAddress': "0xB97EF9Ef8734C71904D8002F8b6Bc66Dd9c48a6E",
            'usdtAddress': "0x9702230A8Ea53601f5cD2dc00fDBc13d4dF4A8c7",
            'wcProjectId': wc_project_id
        }

    @http.route('/my/dex/transaction/save', type='json', auth='user')
    def save_transaction(self, tx_hash, amount_in, currency_in, amount_out=0, transaction_type='buy', wallet_address=None):
        """Save a confirmed transaction to the backend history."""
        try:
            # Check if tx already exists to avoid duplicates
            existing = request.env['web3.dex.transaction'].sudo().search([('tx_hash', '=', tx_hash)], limit=1)
            if existing:
                return {'status': 'exists', 'id': existing.id}
            
            # Create new transaction record
            # We assume frontend checks confirmation.
            
            safe_amount_in = 0.0
            if amount_in:
                try:
                    safe_amount_in = float(amount_in)
                except (ValueError, TypeError):
                    safe_amount_in = 0.0
            
            safe_amount_out = 0.0
            if amount_out:
                try:
                    safe_amount_out = float(amount_out)
                except (ValueError, TypeError):
                    safe_amount_out = 0.0

            tx = request.env['web3.dex.transaction'].sudo().create({
                'user_id': request.env.user.id,
                'tx_hash': tx_hash,
                'wallet_address': wallet_address,
                'transaction_type': transaction_type,
                'amount_in': safe_amount_in,
                'currency_in': currency_in or 'AVAX',
                'amount_out': safe_amount_out,
                'status': 'confirmed' 
            })
            
            return {'status': 'success', 'id': tx.id}
        except Exception as e:
            import logging
            import traceback
            logging.getLogger(__name__).error("Error saving DEX transaction: %s\n%s", str(e), traceback.format_exc())
            return {'status': 'error', 'message': str(e)}

    @http.route('/my/dex/transactions', type='json', auth='user')
    def get_transactions(self, wallet_address=None):
        """Fetch transaction history for the current user."""
        try:
            domain = [('user_id', '=', request.env.user.id)]
            
            if wallet_address:
                # Case insensitive search just in case, though wallet addresses are checksummed usually
                domain.append(('wallet_address', '=ilike', wallet_address))
                
            transactions = request.env['web3.dex.transaction'].sudo().search(domain, order='date desc')
            
            data = []
            for tx in transactions:
                data.append({
                    'id': tx.id,
                    'date': tx.date,
                    'transaction_type': tx.transaction_type, # 'buy' or 'claim'
                    'amount_in': tx.amount_in,
                    'currency_in': tx.currency_in,
                    'amount_out': tx.amount_out,
                    'currency_out': tx.currency_out,
                    'status': tx.status,
                    'tx_hash': tx.tx_hash,
                    'wallet_address': tx.wallet_address,
                })
            return {'status': 'success', 'transactions': data}
        except Exception as e:
            import logging
            import traceback
            logging.getLogger(__name__).error("Error fetching transactions: %s\n%s", str(e), traceback.format_exc())
            return {'status': 'error', 'message': str(e)}

    # =========================================================
    # KYC & MINT MANAGEMENT ROUTES
    # =========================================================

    @http.route('/my/dex/admin/kyc', type='http', auth='user', website=True)
    def web3_dex_kyc_admin_ui(self, address=None, action=None, id=None):
        """Render the KYC Signing Interface for Admins."""
        if not request.env.user.has_group('base.group_system'):
            return request.redirect('/web/login')
            
        contract_address = request.env['ir.config_parameter'].sudo().get_param('web3.dex.contract_address', '0xEcDE6fb8e22d66F521F1AE44D4F16406567CbDC9')
            
        return request.render('ada_dex_semilla.dex_kyc_admin_template', {
            'target_address': address,
            'target_action': action, # 'approve' or 'revoke'
            'kyc_id': id,
            'contract_address': contract_address,
        })

    @http.route('/my/dex/admin/mint', type='http', auth='user', website=True)
    def web3_dex_mint_admin_ui(self):
        """Render the Minting Interface for Admins."""
        if not request.env.user.has_group('base.group_system'):
            return request.redirect('/web/login')
            
        contract_address = request.env['ir.config_parameter'].sudo().get_param('web3.dex.contract_address', '0xEcDE6fb8e22d66F521F1AE44D4F16406567CbDC9')
            
        return request.render('ada_dex_semilla.dex_mint_admin_template', {
            'contract_address': contract_address,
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
