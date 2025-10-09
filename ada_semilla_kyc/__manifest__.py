{
    'name': 'KYC Module',
    'version': '1.0.0',
    'category': 'ADA Tools',
    'summary': 'Sistema de verificación KYC para usuarios individuales y empresariales',
    'description': """
        Este módulo implementa un sistema KYC completo con soporte para tipos personal y empresarial,
        incluyendo uploads de documentos, aceptaciones legales y workflow de aprobación.
    """,
    'author': 'Andrey Delgado Araya',
    'license': 'LGPL-3',
    'website': 'https://www.semilla.cr',
    'depends': ['base', 'website', 'portal'],
    'data': [
        'security/ir.model.access.csv',
        'security/kyc_security.xml',
        'data/mail_template_data.xml',
        'views/kyc_views.xml',
        'views/portal_templates.xml',
        'views/menu_web.xml',
    ],
    'demo': [],
    'installable': True,
    'auto_install': False,
    'application': True,
}