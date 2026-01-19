# -*- coding: utf-8 -*-
from odoo import models, fields, api


class ResConfigSettings(models.TransientModel):
    _inherit = 'res.config.settings'

    # Arbitrator Wallet Configuration
    otc_arbitrator_wallet = fields.Char(
        string='Arbitrator Wallet Address',
        config_parameter='otc.arbitrator_wallet',
        help="The wallet address that acts as the market maker"
    )
    
    # Pricing Configuration
    otc_buy_price = fields.Float(
        string='Arbitrator Buy Price (USD)',
        config_parameter='otc.buy_price',
        digits=(16, 4),
        default=0.50,
        help="Price at which the arbitrator buys SEM tokens"
    )
    
    otc_sell_price = fields.Float(
        string='Arbitrator Sell Price (USD)',
        config_parameter='otc.sell_price',
        digits=(16, 4),
        default=0.85,
        help="Price at which the arbitrator sells SEM tokens"
    )
    
    otc_market_price = fields.Float(
        string='Market Reference Price (USD)',
        config_parameter='otc.market_price',
        digits=(16, 4),
        default=0.75,
        help="Current market reference price for the token"
    )
    
    # Trading Limits
    otc_min_trade_amount = fields.Float(
        string='Minimum Trade Amount (SEM)',
        config_parameter='otc.min_trade_amount',
        digits=(16, 2),
        default=100.0,
        help="Minimum amount of SEM tokens per trade"
    )
    
    otc_max_trade_amount = fields.Float(
        string='Maximum Trade Amount (SEM)',
        config_parameter='otc.max_trade_amount',
        digits=(16, 2),
        default=100000.0,
        help="Maximum amount of SEM tokens per trade"
    )
    
    # Fees
    otc_trade_fee_percent = fields.Float(
        string='Trade Fee (%)',
        config_parameter='otc.trade_fee_percent',
        digits=(16, 2),
        default=0.0,
        help="Fee percentage charged per trade (0 = no fee)"
    )
    
    # Payment Configuration
    otc_usdc_address = fields.Char(
        string='USDC Contract Address',
        config_parameter='otc.usdc_address',
        default='0xB97EF9Ef8734C71904D8002F8b6Bc66Dd9c48a6E',
        help="USDC contract address on Avalanche mainnet"
    )
    
    otc_usdt_address = fields.Char(
        string='USDT Contract Address',
        config_parameter='otc.usdt_address',
        default='0x9702230A8Ea53601f5cD2dc00fDBc13d4dF4A8c7',
        help="USDT contract address on Avalanche mainnet"
    )
    
    # SEM Token Address
    otc_sem_token_address = fields.Char(
        string='SEM Token Address',
        config_parameter='otc.sem_token_address',
        help="SEM ERC20 token contract address on Avalanche"
    )
