from odoo import api, fields, models
from odoo.exceptions import ValidationError
import logging

_logger = logging.getLogger(__name__)


class CryptoCurrency(models.Model):
    _name = 'crypto.currency'
    _description = 'Cryptocurrency'
    _order = 'market_cap desc, name'
    _rec_name = 'name'

    # Basic Information
    name = fields.Char(
        string='Name',
        required=True,
        help='Full name of the cryptocurrency (e.g., Bitcoin)'
    )
    symbol = fields.Char(
        string='Symbol',
        required=True,
        size=10,
        help='Cryptocurrency symbol (e.g., BTC)'
    )
    binance_symbol = fields.Char(
        string='Binance Trading Pair',
        required=True,
        help='Binance trading pair symbol (e.g., BTCUSDT)'
    )
    
    # Display and Status
    active = fields.Boolean(
        string='Active',
        default=True,
        help='Whether to track this cryptocurrency'
    )
    icon_url = fields.Char(
        string='Icon URL',
        help='URL to cryptocurrency icon/logo'
    )
    color = fields.Char(
        string='Chart Color',
        default='#1f77b4',
        help='Color for charts and graphs'
    )
    
    # Current Market Data (updated by scheduled action)
    current_price = fields.Float(
        string='Current Price (USD)',
        digits=(16, 8),
        readonly=True,
        help='Current price in USD'
    )
    price_change_24h = fields.Float(
        string='24h Change (%)',
        digits=(10, 4),
        readonly=True,
        help='24 hour price change percentage'
    )
    price_change_24h_amount = fields.Float(
        string='24h Change Amount (USD)',
        digits=(16, 8),
        readonly=True,
        help='24 hour price change in USD'
    )
    high_24h = fields.Float(
        string='24h High (USD)',
        digits=(16, 8),
        readonly=True,
        help='24 hour highest price'
    )
    low_24h = fields.Float(
        string='24h Low (USD)',
        digits=(16, 8),
        readonly=True,
        help='24 hour lowest price'
    )
    volume_24h = fields.Float(
        string='24h Volume',
        digits=(20, 2),
        readonly=True,
        help='24 hour trading volume'
    )
    market_cap = fields.Float(
        string='Market Cap (USD)',
        digits=(20, 2),
        readonly=True,
        help='Market capitalization in USD'
    )
    
    # Update Information
    last_update = fields.Datetime(
        string='Last Update',
        readonly=True,
        help='When price data was last updated'
    )
    update_count = fields.Integer(
        string='Update Count',
        default=0,
        readonly=True,
        help='Number of successful price updates'
    )
    
    # Relations
    price_history_ids = fields.One2many(
        'crypto.price.history',
        'currency_id',
        string='Price History',
        readonly=True
    )
    
    # Computed Fields
    price_trend = fields.Selection([
        ('up', 'Up'),
        ('down', 'Down'),
        ('stable', 'Stable')
    ], string='Price Trend', compute='_compute_price_trend', store=False)
    
    formatted_price = fields.Char(
        string='Formatted Price',
        compute='_compute_formatted_price',
        store=False
    )
    
    formatted_change = fields.Char(
        string='Formatted Change',
        compute='_compute_formatted_change',
        store=False
    )
    
    @api.depends('price_change_24h')
    def _compute_price_trend(self):
        for record in self:
            if record.price_change_24h > 0.1:
                record.price_trend = 'up'
            elif record.price_change_24h < -0.1:
                record.price_trend = 'down'
            else:
                record.price_trend = 'stable'
    
    @api.depends('current_price')
    def _compute_formatted_price(self):
        for record in self:
            if record.current_price:
                if record.current_price >= 1:
                    record.formatted_price = f"${record.current_price:,.2f}"
                elif record.current_price >= 0.01:
                    record.formatted_price = f"${record.current_price:.4f}"
                else:
                    record.formatted_price = f"${record.current_price:.8f}"
            else:
                record.formatted_price = "$0.00"
    
    @api.depends('price_change_24h')
    def _compute_formatted_change(self):
        for record in self:
            if record.price_change_24h:
                sign = '+' if record.price_change_24h > 0 else ''
                record.formatted_change = f"{sign}{record.price_change_24h:.2f}%"
            else:
                record.formatted_change = "0.00%"
    
    @api.constrains('symbol')
    def _check_symbol_unique(self):
        for record in self:
            if record.symbol:
                existing = self.search([
                    ('symbol', '=', record.symbol),
                    ('id', '!=', record.id)
                ])
                if existing:
                    raise ValidationError(f"Symbol '{record.symbol}' already exists!")
    
    @api.constrains('binance_symbol')
    def _check_binance_symbol_unique(self):
        for record in self:
            if record.binance_symbol:
                existing = self.search([
                    ('binance_symbol', '=', record.binance_symbol),
                    ('id', '!=', record.id)
                ])
                if existing:
                    raise ValidationError(f"Binance symbol '{record.binance_symbol}' already exists!")
    
    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if 'symbol' in vals and vals['symbol']:
                vals['symbol'] = vals['symbol'].upper()
            if 'binance_symbol' in vals and vals['binance_symbol']:
                vals['binance_symbol'] = vals['binance_symbol'].upper()
        return super().create(vals_list)
    
    def write(self, vals):
        if 'symbol' in vals and vals['symbol']:
            vals['symbol'] = vals['symbol'].upper()
        if 'binance_symbol' in vals and vals['binance_symbol']:
            vals['binance_symbol'] = vals['binance_symbol'].upper()
        return super().write(vals)
    
    def update_price_data(self, price_data):
        """Update price data from Binance API response"""
        self.ensure_one()
        
        try:
            update_vals = {
                'current_price': float(price_data.get('lastPrice', 0)),
                'price_change_24h': float(price_data.get('priceChangePercent', 0)),
                'price_change_24h_amount': float(price_data.get('priceChange', 0)),
                'high_24h': float(price_data.get('highPrice', 0)),
                'low_24h': float(price_data.get('lowPrice', 0)),
                'volume_24h': float(price_data.get('volume', 0)),
                'last_update': fields.Datetime.now(),
                'update_count': self.update_count + 1,
            }
            
            self.sudo().write(update_vals)
            
            # Create price history record
            self.env['crypto.price.history'].sudo().create({
                'currency_id': self.id,
                'price': update_vals['current_price'],
                'price_change_24h': update_vals['price_change_24h'],
                'volume_24h': update_vals['volume_24h'],
                'timestamp': update_vals['last_update'],
            })
            
            _logger.info(f"Updated price data for {self.symbol}: ${update_vals['current_price']}")
            return True
            
        except Exception as e:
            _logger.error(f"Error updating price data for {self.symbol}: {str(e)}")
            return False
    
    def action_update_price(self):
        """Manual action to update price for this currency"""
        self.ensure_one()
        binance_service = self.env['binance.service']
        result = binance_service.update_single_currency_price(self)
        
        if result:
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'message': f'Price updated successfully for {self.symbol}',
                    'type': 'success',
                }
            }
        else:
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'message': f'Failed to update price for {self.symbol}',
                    'type': 'danger',
                }
            }
    
    def get_price_chart_data(self, period_days=7):
        """Get price chart data for the specified period"""
        self.ensure_one()
        
        from_date = fields.Datetime.now() - fields.timedelta(days=period_days)
        
        price_history = self.env['crypto.price.history'].search([
            ('currency_id', '=', self.id),
            ('timestamp', '>=', from_date)
        ], order='timestamp')
        
        return [{
            'x': record.timestamp.isoformat(),
            'y': record.price
        } for record in price_history]
    
    @api.model
    def get_dashboard_data(self):
        """Get data for dashboard display"""
        currencies = self.search([('active', '=', True)])
        
        return [{
            'id': currency.id,
            'name': currency.name,
            'symbol': currency.symbol,
            'current_price': currency.current_price,
            'formatted_price': currency.formatted_price,
            'price_change_24h': currency.price_change_24h,
            'formatted_change': currency.formatted_change,
            'price_trend': currency.price_trend,
            'color': currency.color,
            'last_update': currency.last_update.isoformat() if currency.last_update else None,
        } for currency in currencies]