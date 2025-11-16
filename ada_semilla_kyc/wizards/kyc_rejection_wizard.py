from odoo import models, fields, api
import logging

_logger = logging.getLogger(__name__)

class KycRejectionWizard(models.TransientModel):
    _name = 'kyc.rejection.wizard'
    _description = 'Wizard for KYC Rejection Reason'

    rejection_reason = fields.Text(string='Rejection Reason', required=True)
    kyc_id = fields.Many2one('kyc.kyc', string='KYC Application')

    def action_confirm_rejection(self):
        self.ensure_one()
        _logger.info(f"KYC Debug: Wizard confirming rejection for KYC record {self.kyc_id.id} with reason: {self.rejection_reason}")
        if self.kyc_id:
            self.kyc_id.action_reject(self.rejection_reason)
        return {'type': 'ir.actions.act_window_close'}
