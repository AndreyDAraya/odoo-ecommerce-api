# -*- coding: utf-8 -*-
from odoo import http
from odoo.http import request
import json
import logging

_logger = logging.getLogger(__name__)


class Web3Controller(http.Controller):
    
    @http.route('/web3/connect_wallet', type='json', auth='user', methods=['POST'])
    def connect_wallet(self, address, chain_id, wallet_type='metamask'):
        """
        Connect a wallet to the current user
        """
        try:
            # Find or create network
            network = request.env['web3.network'].sudo().search([
                ('chain_id', '=', chain_id)
            ], limit=1)
            
            if not network:
                return {
                    'success': False,
                    'error': f'Network with chain ID {chain_id} not configured'
                }
            
            # Check if wallet already exists
            wallet = request.env['web3.wallet'].search([
                ('address', '=', address),
                ('network_id', '=', network.id),
                ('user_id', '=', request.env.user.id)
            ], limit=1)
            
            if wallet:
                return {
                    'success': True,
                    'wallet_id': wallet.id,
                    'message': 'Wallet already connected'
                }
            
            # Create new wallet
            wallet = request.env['web3.wallet'].create({
                'name': f'{wallet_type.title()} Wallet',
                'address': address,
                'network_id': network.id,
                'wallet_type': wallet_type,
                'user_id': request.env.user.id,
            })
            
            # Update balance
            wallet.action_update_balance()
            
            return {
                'success': True,
                'wallet_id': wallet.id,
                'message': 'Wallet connected successfully'
            }
            
        except Exception as e:
            _logger.error(f'Error connecting wallet: {str(e)}')
            return {
                'success': False,
                'error': str(e)
            }
    
    @http.route('/web3/get_wallet_balance', type='json', auth='user', methods=['POST'])
    def get_wallet_balance(self, wallet_id):
        """
        Get wallet balance from blockchain
        """
        try:
            wallet = request.env['web3.wallet'].browse(wallet_id)
            
            if not wallet.exists():
                return {
                    'success': False,
                    'error': 'Wallet not found'
                }
            
            wallet.action_update_balance()
            
            return {
                'success': True,
                'balance': wallet.balance,
                'balance_usd': wallet.balance_usd,
                'currency': wallet.network_id.native_currency_symbol
            }
            
        except Exception as e:
            _logger.error(f'Error getting wallet balance: {str(e)}')
            return {
                'success': False,
                'error': str(e)
            }
    
    @http.route('/web3/create_transaction', type='json', auth='user', methods=['POST'])
    def create_transaction(self, from_wallet_id, to_address, amount, tx_hash=None):
        """
        Create a transaction record
        """
        try:
            wallet = request.env['web3.wallet'].browse(from_wallet_id)
            
            if not wallet.exists():
                return {
                    'success': False,
                    'error': 'Wallet not found'
                }
            
            transaction = request.env['web3.transaction'].create({
                'from_wallet_id': wallet.id,
                'from_address': wallet.address,
                'to_address': to_address,
                'amount': amount,
                'network_id': wallet.network_id.id,
                'transaction_type': 'transfer',
                'tx_hash': tx_hash,
                'state': 'pending' if tx_hash else 'draft',
            })
            
            return {
                'success': True,
                'transaction_id': transaction.id
            }
            
        except Exception as e:
            _logger.error(f'Error creating transaction: {str(e)}')
            return {
                'success': False,
                'error': str(e)
            }
    
    @http.route('/web3/update_transaction', type='json', auth='user', methods=['POST'])
    def update_transaction(self, transaction_id, tx_hash):
        """
        Update transaction with hash and check status
        """
        try:
            transaction = request.env['web3.transaction'].browse(transaction_id)
            
            if not transaction.exists():
                return {
                    'success': False,
                    'error': 'Transaction not found'
                }
            
            transaction.write({
                'tx_hash': tx_hash,
                'state': 'pending'
            })
            
            # Check transaction status
            transaction.action_check_status()
            
            return {
                'success': True,
                'state': transaction.state
            }
            
        except Exception as e:
            _logger.error(f'Error updating transaction: {str(e)}')
            return {
                'success': False,
                'error': str(e)
            }
    
    @http.route('/web3/get_networks', type='json', auth='user', methods=['GET'])
    def get_networks(self):
        """
        Get list of available networks
        """
        try:
            networks = request.env['web3.network'].search([
                ('active', '=', True)
            ])
            
            network_list = []
            for network in networks:
                network_list.append({
                    'id': network.id,
                    'name': network.name,
                    'chain_id': network.chain_id,
                    'rpc_url': network.rpc_url,
                    'explorer_url': network.explorer_url,
                    'currency_symbol': network.native_currency_symbol,
                    'is_default': network.is_default,
                })
            
            return {
                'success': True,
                'networks': network_list
            }
            
        except Exception as e:
            _logger.error(f'Error getting networks: {str(e)}')
            return {
                'success': False,
                'error': str(e)
            }
