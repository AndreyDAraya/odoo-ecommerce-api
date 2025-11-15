# Constants for KYC module selections
from odoo import _

MARITAL_STATUS_SELECTION = [
    ('single', _('Single')),
    ('married', _('Married')),
    ('divorced', _('Divorced')),
    ('widowed', _('Widowed'))
]

ID_TYPE_SELECTION = [
    ('cedula', _('ID Card')),
    ('pasaporte', _('Passport'))
]

INVESTMENT_TYPE_SELECTION = [
    ('personal', _('Personal')),
    ('company', _('Company'))
]

STATE_SELECTION = [
    ('draft', _('Draft')),
    ('submitted', _('Submitted')),
    ('approved', _('Approved')),
    ('rejected', _('Rejected'))
]