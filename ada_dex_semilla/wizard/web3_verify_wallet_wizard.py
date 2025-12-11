# -*- coding: utf-8 -*-
from odoo import models, fields, api, _
from odoo.exceptions import UserError, ValidationError
import secrets
import logging

_logger = logging.getLogger(__name__)


class Web3VerifyWalletWizard(models.TransientModel):
    _name = 'web3.verify.wallet.wizard'
    _description = 'Verify Wallet Ownership Wizard'

    wallet_id = fields.Many2one(
        'web3.wallet',
        string='Wallet',
        required=True,
        ondelete='cascade'
    )
    
    wallet_address = fields.Char(
        string='Wallet Address',
        related='wallet_id.address',
        readonly=True
    )
    
    verification_message = fields.Char(
        string='Message to Sign',
        readonly=True,
        help='This message will be signed with your wallet to verify ownership'
    )
    
    signature = fields.Text(
        string='Signature',
        help='Paste the signature from MetaMask here'
    )
    
    state = fields.Selection([
        ('draft', 'Generate Message'),
        ('waiting', 'Waiting for Signature'),
        ('done', 'Verified'),
    ], default='draft', string='State')
    
    instructions = fields.Html(
        string='Instructions',
        compute='_compute_instructions'
    )
    
    @api.depends('state', 'verification_message')
    def _compute_instructions(self):
        for record in self:
            if record.state == 'draft':
                record.instructions = """
                    <h4>Step 1: Generate Verification Message</h4>
                    <p>Click "Generate Message" to create a unique message for signing.</p>
                """
            elif record.state == 'waiting':
                record.instructions = f"""
                    <h4>Step 2: Sign the Message with MetaMask</h4>
                    <ol>
                        <li>Copy the message below</li>
                        <li>Open MetaMask</li>
                        <li>Click on the three dots (⋮) → Account Details → Sign Message</li>
                        <li>Paste the message: <strong>{record.verification_message}</strong></li>
                        <li>Sign the message</li>
                        <li>Copy the signature and paste it in the "Signature" field below</li>
                    </ol>
                    <p><strong>Message to sign:</strong></p>
                    <pre style="background: #f5f5f5; padding: 10px; border-radius: 5px;">{record.verification_message}</pre>
                """
            else:
                record.instructions = """
                    <h4>✅ Wallet Verified Successfully!</h4>
                    <p>Your wallet ownership has been verified.</p>
                """
    
    @api.model
    def default_get(self, fields_list):
        res = super(Web3VerifyWalletWizard, self).default_get(fields_list)
        
        # Get wallet from context
        wallet_id = self.env.context.get('default_wallet_id')
        if wallet_id:
            res['wallet_id'] = wallet_id
        
        return res
    
    def action_generate_message(self):
        """Generate a unique verification message"""
        self.ensure_one()
        
        # Generate a random nonce for security
        nonce = secrets.token_hex(16)
        
        # Create verification message
        message = f"Verify wallet ownership for Odoo\nWallet: {self.wallet_address}\nNonce: {nonce}\nTimestamp: {fields.Datetime.now()}"
        
        self.write({
            'verification_message': message,
            'state': 'waiting'
        })
        
        return {
            'type': 'ir.actions.act_window',
            'res_model': 'web3.verify.wallet.wizard',
            'res_id': self.id,
            'view_mode': 'form',
            'target': 'new',
        }
    
    def action_verify_signature(self):
        """Verify the signature and mark wallet as verified"""
        self.ensure_one()
        
        if not self.signature:
            raise UserError(_('Please provide a signature'))
        
        try:
            from web3 import Web3
            from eth_account.messages import encode_defunct
            
            # Encode the message
            message = encode_defunct(text=self.verification_message)
            
            # Recover the address from signature
            w3 = Web3()
            recovered_address = w3.eth.account.recover_message(
                message,
                signature=self.signature
            )
            
            # Convert both addresses to checksum format for comparison
            wallet_address = Web3.to_checksum_address(self.wallet_address)
            recovered_address = Web3.to_checksum_address(recovered_address)
            
            # Verify the signature matches the wallet address
            if recovered_address.lower() != wallet_address.lower():
                raise UserError(_(
                    'Signature verification failed!\n'
                    'Expected address: %s\n'
                    'Recovered address: %s\n'
                    'Please make sure you signed with the correct wallet.'
                ) % (wallet_address, recovered_address))
            
            # Mark wallet as verified
            self.wallet_id.write({
                'is_verified': True,
                'verification_message': self.verification_message,
                'verification_signature': self.signature,
                'verification_date': fields.Datetime.now()
            })
            
            self.state = 'done'
            
            _logger.info(
                'Wallet %s verified successfully for user %s',
                self.wallet_address,
                self.env.user.name
            )
            
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': _('Wallet Verified!'),
                    'message': _('Your wallet ownership has been verified successfully.'),
                    'type': 'success',
                    'sticky': False,
                }
            }
            
        except ImportError:
            raise UserError(_(
                'Web3 library not installed. '
                'Please install it using: pip install web3'
            ))
        except Exception as e:
            _logger.error('Signature verification failed: %s', str(e))
            raise UserError(_('Signature verification failed: %s') % str(e))
    
    def action_close(self):
        """Close the wizard"""
        return {'type': 'ir.actions.act_window_close'}
