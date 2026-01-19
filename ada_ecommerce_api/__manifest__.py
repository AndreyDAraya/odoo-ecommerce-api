{
    'name': 'E-commerce API',
    'version': '19.0.1.0.0',
    'summary': 'REST API endpoints for e-commerce mobile app',
    'description': """
        Custom REST API module for e-commerce mobile application.
        
        Features:
        - Product listing and search
        - Shopping cart management
        - Order creation and tracking
        - User authentication (JWT)
    """,
    'author': 'Innovation Lab',
    'website': 'https://www.innovationlab.cr',
    'category': 'Website/E-commerce',
    'license': 'LGPL-3',
    'depends': ['base', 'sale', 'product', 'website_sale', 'contacts'],
    'data': [
        'security/ir.model.access.csv',
    ],
    'installable': True,
    'application': True,
    'auto_install': False,
}
