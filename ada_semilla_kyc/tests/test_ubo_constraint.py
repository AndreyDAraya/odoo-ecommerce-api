
# verification_script.py
from odoo import api, SUPERUSER_ID
from odoo.tests.common import TransactionCase
from odoo.exceptions import ValidationError
import unittest

class TestKycUbo(TransactionCase):

    def setUp(self):
        super(TestKycUbo, self).setUp()
        self.kyc = self.env['kyc.kyc'].create({'user_id': self.env.user.id})

    def test_individual_ubo_valid(self):
        # Should succeed
        self.env['kyc.ubo'].create({
            'kyc_id': self.kyc.id,
            'name': 'John Doe',
            'ownership_percentage': 50,
            'is_company': False
        })
        print("Success: Individual UBO created")

    def test_company_ubo_invalid_no_children(self):
        # Should fail
        with self.assertRaises(ValidationError):
            self.env['kyc.ubo'].create({
                'kyc_id': self.kyc.id,
                'name': 'Big Corp',
                'ownership_percentage': 50,
                'is_company': True,
                'child_ubo_ids': []
            })
        print("Success: Company UBO without children failed")

    def test_company_ubo_valid_with_children(self):
        # Should succeed
        # Note: In Odoo create, One2many can be created inline
        self.env['kyc.ubo'].create({
            'kyc_id': self.kyc.id,
            'name': 'Big Corp Valid',
            'ownership_percentage': 50,
            'is_company': True,
            'child_ubo_ids': [
                (0, 0, {
                    'kyc_id': self.kyc.id,
                    'name': 'Child Owner',
                    'ownership_percentage': 100,
                    'is_company': False
                })
            ]
        })
        print("Success: Company UBO with children created")

if __name__ == '__main__':
    # Can't run directly without Odoo context, but this file is intended to be run via odoo shell or similar context if available.
    # Since I don't have full odoo shell access easily via run_command without setup, 
    # I might just rely on code review or try to inject this into a temporary test module if possible.
    # Or I can use `odoo-bin shell` if available.
    print("Verification script written.")
