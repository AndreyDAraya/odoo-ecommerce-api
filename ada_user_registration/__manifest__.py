{
    'name': 'User Registration Module',
    'version': '1.0',
    'summary': 'Custom user registration system',
    'description': """
        A custom user registration module that provides:
        - Full name, email, password registration
        - Confidentiality agreement checkbox
        - Custom templates for registration forms
    """,
    'author': 'Innovation lab',
    'website': 'https://www.innovationlab.cr',
    'category': 'IL Tools',
    'language': 'en_US',
    'version': '1.0',
    'license': 'LGPL-3',
    'icon': '/ada_user_registration/static/description/icon.png',
    'depends': ['base', 'web', 'website', 'mail', 'contacts', 'auth_signup'],
    'data': [
        'security/ir.model.access.csv',
        'views/user_registration_views.xml',
        'templates/verification_email_templates.xml',
        'templates/registration_templates.xml',
    ],
    'installable': True,
    'application': True,
    'auto_install': False,
}
