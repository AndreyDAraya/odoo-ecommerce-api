# -*- coding: utf-8 -*-
{
    'name': 'ADA DEX Semilla - Web3 Connector',
    'version': '19.0.1.0.0',
    'category': 'Finance/Web3',
    'summary': 'Web3 integration with MetaMask, Ethereum, and Avalanche smart contracts - ADA Innovation Lab',
    'description': """
        ADA DEX Semilla - Web3 Connector
        =================================
        
        Complete Web3 integration module for Odoo that enables:
        
        🔗 Wallet Integration:
        - MetaMask connection and management
        - Multiple wallet support
        - Real-time balance tracking
        - Transaction history
        
        ⛓️ Blockchain Networks:
        - Ethereum Mainnet & Testnets (Sepolia, Goerli)
        - Avalanche C-Chain & Fuji Testnet
        - Custom RPC configuration
        - Automatic network switching
        
        📝 Smart Contracts:
        - Deploy contracts from Odoo
        - Interact with existing contracts
        - ABI management
        - Event monitoring
        - Function calls (read/write)
        
        💸 Transactions:
        - Send ETH/AVAX
        - ERC-20 token transfers
        - Message signing
        - Gas estimation
        - Transaction tracking
        
        📊 Integration Features:
        - Web3 Dashboard
        - Transaction reports
        - Accounting integration
        - Real-time notifications
        - Webhook support
        
        Developed by ADA Innovation Lab for decentralized finance integration.
        
        Dependencies:
        - web3 (Python library for blockchain interaction)
        - eth-account (Ethereum account management)
        - requests (HTTP requests)
    """,
    'author': 'ADA Innovation Lab',
    'website': 'https://ada.innovationlab.cr',
    'license': 'LGPL-3',
    'depends': [
        'base',
        'web',
        'mail',  # For chatter functionality
        'account',  # For accounting integration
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
        # Data
        'data/web3_network_data.xml',
        'data/web3_token_data.xml',
        'data/dex_sequence.xml',
        
        # Views
        'views/web3_wallet_views.xml',
        'views/web3_network_views.xml',
        'views/web3_contract_views.xml',
        'views/web3_transaction_views.xml',
        'views/dex_transaction_views.xml',
        'views/web3_token_views.xml',
        'views/web3_dashboard_views.xml',
        'views/ada_dex_semilla_menus.xml',
        'views/web3_dex_templates.xml',
        
        # Wizards
        'wizard/web3_send_transaction_wizard_views.xml',
        'wizard/web3_deploy_contract_wizard_views.xml',
        'wizard/web3_verify_wallet_wizard_views.xml',
    ],
    'demo': [
        'demo/web3_demo_data.xml',
    ],
    'assets': {
        'web.assets_backend': [
            # CSS
            'ada_dex_semilla/static/src/css/web3_styles.css',
            
            # JavaScript Libraries
            'ada_dex_semilla/static/src/lib/web3.min.js',
            
            # JavaScript Components
            'ada_dex_semilla/static/src/js/metamask_connector.js',
            'ada_dex_semilla/static/src/js/web3_integration.js',
            'ada_dex_semilla/static/src/js/web3_dashboard.js',
        ],
        'web.assets_frontend': [
            # DEX Dashboard Libraries
            'ada_dex_semilla/static/lib/ethers.js',
            
            # DEX Dashboard Styles
            'ada_dex_semilla/static/src/css/dex_style.css',
            
            # DEX Dashboard App
            'ada_dex_semilla/static/src/xml/dex_dashboard.xml',
            'ada_dex_semilla/static/src/js/dex_dashboard.js',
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
