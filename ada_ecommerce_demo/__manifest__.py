{
    'name': 'E-commerce Demo Data',
    'version': '19.0.1.0.0',
    'summary': 'Demo data for e-commerce (Shoes & Clothes)',
    'description': """
        Adds demo products for testing the e-commerce app:
        - Shoes (Sneakers, Boots, etc.)
        - Clothes (T-Shirts, Jeans, etc.)
    """,
    'author': 'Innovation Lab',
    'category': 'Hidden',
    'license': 'LGPL-3',
    'depends': ['product', 'sale', 'website_sale'],
    'data': [
        'data/products.xml',
    ],
    'installable': True,
    'application': False,
}
