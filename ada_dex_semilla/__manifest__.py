# -*- coding: utf-8 -*-
{
    'name': 'DEX Semilla',
    'version': '19.0.1.0.0',
    'category': 'IL Tools',
    'summary': 'Simple DEX Integration for Semilla Token - ADA Innovation Lab',
    'description': """
        Dex Semilla - Token Exchange Module
        ====================================
        
        Dedicated module for the Semilla Token DEX interface.
        
        Features:
        - 🛒 Buy Tokens: Interface to purchase SEM with AVAX or Stablecoins (USDC/USDT).
        - 💰 Claim Rewards: Claim earned rewards from the contract.
        - 📈 Dashboard: Real-time price stats and user balances.
        - 📜 History: Full transaction history tracking in Odoo backend.
        - 🦊 Wallet Support: Core, MetaMask, and SafePal integration.
        
        Designed for strict tracking and simple user interaction.
    """,
    'author': 'ADA Innovation Lab',
    'website': 'https://innovationlab.cr',
    'license': 'LGPL-3',
    'depends': [
        'base',
        'web',
        'mail',  # For chatter functionality
        'account',  # For accounting integration
        'website', # Required for frontend and html_editor assets
        'portal', # Required for portal home inheritance
    ],
    'external_dependencies': {
        'python': [
            'web3',
            'eth-account',
            'eth-utils',
            'requests',
        ],
    },
    'data': [
        # Security
        'security/ada_dex_semilla_security.xml',
        'security/ir.model.access.csv',
        
        # Data
        'data/dex_sequence.xml',
        'data/dex_config_data.xml',
        
        # Views
        'views/res_config_settings_views.xml',
        'views/dex_transaction_views.xml',
        'views/dex_kyc_views.xml',
        'views/ada_dex_semilla_menus.xml',
        'views/web3_dex_templates.xml',
        'views/dex_portal_templates.xml',
    ],
    'demo': [],
    'assets': {
        'web.assets_frontend': [
            # DEX Dashboard App (Styles, Templates, Logic)
            'ada_dex_semilla/static/src/scss/dex_dashboard.scss',
            'ada_dex_semilla/static/src/xml/dex_dashboard.xml',
            'ada_dex_semilla/static/src/js/dex_dashboard.js',
        ],
        'ada_dex_semilla.assets_libs': [
            # Heavy libraries loaded only on DEX page
            'ada_dex_semilla/static/lib/ethers.js',
            'ada_dex_semilla/static/lib/walletconnect-provider.js',
        ],
    },

    'images': [
        'static/description/icon.png',
        'static/description/banner.png',
    ],
    'installable': True,
    'auto_install': False,
    'application': True,
    'sequence': 5,
    'price': 0.00,
    'currency': 'USD',
}
