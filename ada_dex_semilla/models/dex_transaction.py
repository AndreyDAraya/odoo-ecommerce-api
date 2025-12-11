from odoo import models, fields, api

class DexTransaction(models.Model):
    _name = 'web3.dex.transaction'
    _description = 'Historial de Transacciones DEX'
    _order = 'create_date desc'

    name = fields.Char(string='Referencia', required=True, copy=False, readonly=True, default=lambda self: ('Nuevo'))
    
    user_id = fields.Many2one('res.users', string='Usuario', default=lambda self: self.env.user, required=True)
    partner_id = fields.Many2one('res.partner', related='user_id.partner_id', string='Contacto', store=True)
    
    tx_hash = fields.Char(string='Hash de Transacción', required=True)
    wallet_address = fields.Char(string='Wallet Address', index=True, help="Address that signed/executed the transaction")
    transaction_type = fields.Selection([
        ('buy', 'Compra de Tokens'),
        ('claim', 'Reclamo de Recompensas'),
        ('mint', 'Minteo de Tokens')
    ], string='Tipo', required=True, default='buy')
    
    amount_in = fields.Float(string='Monto Enviado', digits=(16, 6))
    currency_in = fields.Char(string='Moneda Enviada') # 'AVAX', 'USDC', 'USDT'
    
    amount_out = fields.Float(string='Monto Recibido', digits=(16, 6))
    currency_out = fields.Char(string='Moneda Recibida', default='SEM')
    
    status = fields.Selection([
        ('pending', 'Pendiente'),
        ('confirmed', 'Confirmado'),
        ('failed', 'Fallido')
    ], string='Estado', default='confirmed')
    
    date = fields.Datetime(string='Fecha', default=fields.Datetime.now)

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', 'Nuevo') == 'Nuevo':
                vals['name'] = self.env['ir.sequence'].next_by_code('web3.dex.transaction') or 'DEX000'
        return super(DexTransaction, self).create(vals_list)
