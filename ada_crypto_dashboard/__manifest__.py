{
    'name': 'ADA Cryptocurrency Dashboard',
    'version': '19.0.1.0.0',
    'category': 'Finance',
    'summary': 'Real-time cryptocurrency price monitoring dashboard using Binance API - ADA Innovation Lab',
    'description': """
        ADA Cryptocurrency Dashboard
        ============================
        
        This module provides a comprehensive cryptocurrency price monitoring dashboard 
        that integrates with Binance API to fetch real-time prices and display them 
        using native Odoo dashboard widgets.
        
        Features:
        - Real-time price monitoring for major cryptocurrencies
        - Historical price charts and trends
        - Automated data updates via scheduled actions
        - Native Odoo dashboard integration
        - Support for Bitcoin, Ethereum, Avalanche, Solana, Dogecoin, XRP, and PEPE
        
        Developed by ADA Innovation Lab for efficient cryptocurrency tracking.
        
        Dependencies:
        - requests (for API calls)
    """,
    'author': 'ADA Innovation Lab',
    'website': 'https://ada.innovationlab.cr',
    'license': 'LGPL-3',
    'depends': [
        'base',
        'web',
    ],
    'external_dependencies': {
        'python': ['requests'],
    },
    'data': [
        'security/ada_crypto_dashboard_security.xml',
        'security/ir.model.access.csv',
        'views/crypto_currency_views.xml',
        'views/crypto_price_history_views.xml',
        'views/ada_crypto_dashboard_views.xml',
        'views/ada_crypto_dashboard_menus.xml',
        'data/crypto_currency_data.xml',
        'data/ada_crypto_dashboard_cron.xml',
    ],
    'demo': [
        'demo/crypto_demo_data.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'ada_crypto_dashboard/static/src/css/ada_crypto_dashboard.css',
            'ada_crypto_dashboard/static/src/js/ada_crypto_dashboard.js',
        ],
    },
    'installable': True,
    'auto_install': False,
    'application': True,
    'sequence': 10,
}