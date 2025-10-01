# -*- coding: utf-8 -*-
{
    'name': 'Web Tailwind CSS 4+',
    'version': '19.0.1.0.0',
    'category': 'Web',
    'summary': 'Integración de Tailwind CSS 4+ para Odoo 19',
    'description': """
Web Tailwind CSS 4+
===================

Este módulo proporciona integración de Tailwind CSS 4+ para Odoo 19.
Permite usar Tailwind CSS en cualquier módulo de Odoo de manera sencilla.

Características:
----------------
* Tailwind CSS 4+ integrado
* Sistema de build automático
* Fácil de usar en cualquier módulo
* Configuración personalizable

Uso:
----
1. Instala este módulo
2. Agrega 'web_tailwind' como dependencia en tu módulo
3. Usa las clases de Tailwind en tus templates

    """,
    'author': 'ADA',
    'website': 'https://www.ada.cr',
    'license': 'LGPL-3',
    'depends': [
        'web',
    ],
    'data': [],
    'assets': {
        'web.assets_backend': [
            'web_tailwind/static/src/css/tailwind.output.css',
        ],
        'web.assets_frontend': [
            'web_tailwind/static/src/css/tailwind.output.css',
        ],
    },
    'installable': True,
    'application': False,
    'auto_install': False,
}