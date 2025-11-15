from odoo import models, fields, api, _
from odoo.exceptions import ValidationError

class KycPersonalMixin(models.AbstractModel):
    _name = 'kyc.personal.mixin'
    _description = 'Mixin for Personal Investment KYC Fields'

    # Personal investment fields
    identity_proof = fields.Binary(string=_('Identity Proof'))
    identity_proof_filename = fields.Char()
    selfie_with_id = fields.Binary(string=_('Selfie with ID'))
    selfie_with_id_filename = fields.Char()
    address_proof = fields.Binary(string=_('Address Proof'))
    address_proof_filename = fields.Char()
    wallet_address = fields.Char(string=_('Wallet Address'))
    personal_comments = fields.Text(string=_('Comments'))

    @api.constrains('wallet_address')
    def _check_wallet_unique(self):
        for record in self:
            if record.wallet_address:
                existing = self.search([
                    ('wallet_address', '=', record.wallet_address),
                    ('user_id', '=', record.user_id.id),
                    ('id', '!=', record.id)
                ])
                if existing:
                    raise ValidationError(_('The wallet address is already registered for this user.'))

    @api.constrains('investment_type', 'identity_proof', 'selfie_with_id', 'address_proof', 'wallet_address', 'state')
    def _check_personal_fields(self):
        for record in self:
            if record.state == 'submitted' and record.investment_type == 'personal':
                if not record.identity_proof:
                    raise ValidationError(_('Identity proof is required for personal investment.'))
                if not record.selfie_with_id:
                    raise ValidationError(_('Selfie with ID is required for personal investment.'))
                if not record.address_proof:
                    raise ValidationError(_('Address proof is required for personal investment.'))
                if not record.wallet_address:
                    raise ValidationError(_('Wallet address is required for personal investment.'))