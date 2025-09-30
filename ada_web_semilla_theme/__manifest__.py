{
    'name': 'Ada Semilla Web Theme',
    'version': '19.0.1.0.0',
    'category': 'Theme/Website',
    'summary': 'Professional theme for Semilla - Sustainable token ecosystem and DeFi solutions',
    'description': """
Ada Semilla Web Theme
=====================

Professional theme designed for Semilla's decentralized exchange and token ecosystem.

� SEMILLA FOCUS:
- DEX (Decentralized Exchange) platform
- SEM token ecosystem
- Sustainable blockchain solutions
- DeFi (Decentralized Finance) applications
- Wallet integration and management
- Token trading and swapping

🎨 DESIGN FEATURES:
- Semilla brand colors (green, earth tones)
- Sustainable and eco-friendly visual elements
- Blockchain and DeFi illustrations
- Modern CSS3 effects and animations
- Responsive layouts for DeFi users
- Professional typography system

🚀 PERFECT FOR:
- Decentralized exchanges
- Token ecosystem platforms
- DeFi applications
- Sustainable blockchain projects
- Wallet management systems
- Cryptocurrency trading platforms

Designed specifically for Semilla - Costa Rica's premier sustainable
token ecosystem and decentralized exchange platform focused on 
environmental sustainability and DeFi innovation.
    """,
    'author': 'Ada Innovation Labs',
    'website': 'https://dex.semilla.cr',
    'license': 'LGPL-3',
    'depends': ['website'],
    'data': [
        'data/presets.xml',
        'data/theme_data.xml',
        'views/layout.xml',
        'views/header.xml',
        'views/footer.xml',
        'views/homepage.xml',
        'views/snippets.xml',
    ],
    'assets': {
        # Primary variables for theme customization
        'web._assets_primary_variables': [
            'ada_web_semilla_theme/static/src/scss/primary_variables.scss',
        ],
        # Frontend assets following Odoo 19 guidelines
        'web.assets_frontend': [
            # Theme SCSS files
            'ada_web_semilla_theme/static/src/scss/ada_web_semilla_theme.scss',
            # CSS override for navbar thickness (more reliable)
            'ada_web_semilla_theme/static/src/css/navbar_override.css',
            # Theme JS
            'ada_web_semilla_theme/static/src/js/ada_web_semilla_theme.js',
        ],
    },
    'images': [
        'static/description/icon.png',
    ],
    'installable': True,
    'auto_install': False,
    'application': True,
    'theme': True,
}