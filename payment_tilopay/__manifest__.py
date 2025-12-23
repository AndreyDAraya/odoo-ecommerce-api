# -*- coding: utf-8 -*-
{
    'name': 'Payment Provider: TiloPay',
    'version': '1.0',
    'category': 'IL Tools',
    'sequence': 350,
    'summary': 'A Costa Rican payment provider.',
    'description': " ",  # Placeholder for now
    'author': 'Odoo Community',  # Or user's preference
    'website': 'https://tilopay.com',
    'depends': ['payment'],
    'data': [
        'views/payment_provider_views.xml',
        'views/payment_transaction_views.xml',
        'views/payment_tilopay_templates.xml',
        'data/payment_method_data.xml',
        'data/payment_provider_data.xml',
    ],
    'application': False,
    'license': 'LGPL-3',
}
