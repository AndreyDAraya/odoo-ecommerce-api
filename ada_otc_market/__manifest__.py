# -*- coding: utf-8 -*-
{
    'name': 'OTC Market - Semilla',
    'version': '19.0.1.0.0',
    'category': 'IL Tools',
    'summary': 'OTC Market for SEM Token Trading - P2P & Arbitrator',
    'description': """
        OTC Market Module for Semilla Token
        ====================================
        
        Peer-to-peer and arbitrator-based OTC trading for the SEM token on Avalanche.
        
        Features:
        - 📋 Order Book: Create buy/sell orders at desired prices
        - 🤝 P2P Trading: Match orders directly with other users
        - 🏦 Arbitrator Wallet: Market-maker with fixed buy/sell prices
        - 🔐 KYC Integration: Only verified users can trade
        - 📊 Trade History: Full audit trail in Odoo backend
        - 💰 Configurable Prices: Admin-controlled arbitrator pricing
        
        Designed for secure, trackable OTC token trading.
    """,
    'author': 'ADA Innovation Lab',
    'website': 'https://innovationlab.cr',
    'license': 'LGPL-3',
    'depends': [
        'base',
        'web',
        'mail',
        'website',
        'portal',
        'ada_dex_semilla',  # For KYC and Web3 integration
    ],
    'external_dependencies': {
        'python': [],
    },
    'data': [
        # Security - Groups first
        'security/otc_security.xml',
        'security/ir.model.access.csv',
        
        # Data
        'data/otc_sequence.xml',
        'data/otc_config_data.xml',
        
        # Views
        'views/otc_order_views.xml',
        'views/otc_trade_views.xml',
        'views/res_config_settings_views.xml',
        'views/otc_menus.xml',
        'views/otc_portal_templates.xml',
        
        # Security - Rules (after views so models are registered)
        'security/otc_rules.xml',
    ],
    'assets': {
        'web.assets_frontend': [
            'ada_otc_market/static/src/scss/otc_market.scss',
            'ada_otc_market/static/src/xml/otc_market.xml',
            'ada_otc_market/static/src/js/otc_market.js',
        ],
    },
    'images': [
        'static/description/icon.png',
    ],
    'installable': True,
    'auto_install': False,
    'application': True,
    'sequence': 6,
}
