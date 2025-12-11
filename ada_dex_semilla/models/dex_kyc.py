# -*- coding: utf-8 -*-
from odoo import models, fields, api
from odoo.exceptions import UserError

class DexKyc(models.Model):
    _name = 'web3.dex.kyc'
    _description = 'Gestión de KYC para DEX'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'create_date desc'

    name = fields.Char(string='Nombre / Referencia', required=True, tracking=True)
    partner_id = fields.Many2one('res.partner', string='Contacto Asociado')
    
    wallet_address = fields.Char(string='Dirección de Billetera', required=True, tracking=True)
    
    status = fields.Selection([
        ('pending', 'Pendiente'),
        ('approved', 'Aprobado'),
        ('rejected', 'Rechazado'),
    ], string='Estado KYC', default='pending', tracking=True)

    tx_hash = fields.Char(string='Hash de Transacción', readonly=True)
    last_updated = fields.Datetime(string='Última Actualización', default=fields.Datetime.now)

    def action_approve_kyc(self):
        """ Redirect to frontend to sign the approval transaction """
        self.ensure_one()
        return {
            'type': 'ir.actions.act_url',
            'url': f'/my/dex/admin/kyc?address={self.wallet_address}&action=approve&id={self.id}',
            'target': 'self',
        }

    def action_revoke_kyc(self):
        """ Redirect to frontend to sign the revoke transaction """
        self.ensure_one()
        return {
            'type': 'ir.actions.act_url',
            'url': f'/my/dex/admin/kyc?address={self.wallet_address}&action=revoke&id={self.id}',
            'target': 'self',
        }

    @api.model
    def update_status_from_tx(self, kyc_id, status, tx_hash):
        """ Called by controller after successful blockchain transaction """
        record = self.browse(int(kyc_id))
        if record:
            record.write({
                'status': 'approved' if status else 'rejected',
                'tx_hash': tx_hash,
                'last_updated': fields.Datetime.now()
            })
            return True
        return False
