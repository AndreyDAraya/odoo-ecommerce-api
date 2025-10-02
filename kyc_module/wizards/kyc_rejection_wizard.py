from odoo import models, fields, api

class KycRejectionWizard(models.TransientModel):
    _name = 'kyc.rejection.wizard'
    _description = 'Wizard para Motivo de Rechazo KYC'

    rejection_reason = fields.Text(string='Motivo del Rechazo', required=True)
    kyc_id = fields.Many2one('kyc.kyc', string='Solicitud KYC')

    def action_confirm_rejection(self):
        self.ensure_one()
        if self.kyc_id:
            self.kyc_id.action_reject(self.rejection_reason)
        return {'type': 'ir.actions.act_window_close'}