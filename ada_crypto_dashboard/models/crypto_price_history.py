from odoo import api, fields, models
import logging

_logger = logging.getLogger(__name__)


class CryptoPriceHistory(models.Model):
    _name = 'crypto.price.history'
    _description = 'Cryptocurrency Price History'
    _order = 'timestamp desc'
    _rec_name = 'display_name'

    # Relations
    currency_id = fields.Many2one(
        'crypto.currency',
        string='Cryptocurrency',
        required=True,
        ondelete='cascade',
        index=True
    )
    
    # Price Data
    price = fields.Float(
        string='Price (USD)',
        required=True,
        digits=(16, 8),
        help='Price in USD at this timestamp'
    )
    price_change_24h = fields.Float(
        string='24h Change (%)',
        digits=(10, 4),
        help='24 hour price change percentage at this timestamp'
    )
    volume_24h = fields.Float(
        string='24h Volume',
        digits=(20, 2),
        help='24 hour trading volume at this timestamp'
    )
    
    # Timestamp
    timestamp = fields.Datetime(
        string='Timestamp',
        required=True,
        default=fields.Datetime.now,
        index=True,
        help='When this price data was recorded'
    )
    
    # Computed Fields
    display_name = fields.Char(
        string='Display Name',
        compute='_compute_display_name',
        store=True
    )
    
    formatted_price = fields.Char(
        string='Formatted Price',
        compute='_compute_formatted_price',
        store=False
    )
    
    @api.depends('currency_id.symbol', 'price', 'timestamp')
    def _compute_display_name(self):
        for record in self:
            if record.currency_id and record.timestamp:
                record.display_name = f"{record.currency_id.symbol} - ${record.price:.2f} ({record.timestamp.strftime('%Y-%m-%d %H:%M')})"
            else:
                record.display_name = "Price History"
    
    @api.depends('price')
    def _compute_formatted_price(self):
        for record in self:
            if record.price:
                if record.price >= 1:
                    record.formatted_price = f"${record.price:,.2f}"
                elif record.price >= 0.01:
                    record.formatted_price = f"${record.price:.4f}"
                else:
                    record.formatted_price = f"${record.price:.8f}"
            else:
                record.formatted_price = "$0.00"
    
    @api.model
    def cleanup_old_records(self, days_to_keep=30):
        """Remove price history records older than specified days"""
        cutoff_date = fields.Datetime.now() - fields.timedelta(days=days_to_keep)
        
        old_records = self.search([('timestamp', '<', cutoff_date)])
        count = len(old_records)
        
        if count > 0:
            old_records.unlink()
            _logger.info(f"Cleaned up {count} old price history records")
        
        return count
    
    @api.model
    def get_price_data_for_chart(self, currency_id, period_hours=168):  # 7 days default
        """Get price data formatted for chart display"""
        currency = self.env['crypto.currency'].browse(currency_id)
        if not currency.exists():
            return []
        
        from_date = fields.Datetime.now() - fields.timedelta(hours=period_hours)
        
        price_history = self.search([
            ('currency_id', '=', currency_id),
            ('timestamp', '>=', from_date)
        ], order='timestamp')
        
        return [{
            'x': record.timestamp.isoformat(),
            'y': record.price,
            'volume': record.volume_24h,
            'change': record.price_change_24h
        } for record in price_history]
    
    @api.model
    def get_price_statistics(self, currency_id, period_hours=24):
        """Get price statistics for a currency over a period"""
        currency = self.env['crypto.currency'].browse(currency_id)
        if not currency.exists():
            return {}
        
        from_date = fields.Datetime.now() - fields.timedelta(hours=period_hours)
        
        price_history = self.search([
            ('currency_id', '=', currency_id),
            ('timestamp', '>=', from_date)
        ], order='timestamp')
        
        if not price_history:
            return {}
        
        prices = [record.price for record in price_history]
        
        return {
            'currency_symbol': currency.symbol,
            'current_price': prices[-1] if prices else 0,
            'highest_price': max(prices) if prices else 0,
            'lowest_price': min(prices) if prices else 0,
            'average_price': sum(prices) / len(prices) if prices else 0,
            'price_change': ((prices[-1] - prices[0]) / prices[0] * 100) if len(prices) > 1 and prices[0] > 0 else 0,
            'data_points': len(prices),
            'period_hours': period_hours,
        }
    
    @api.model
    def get_top_gainers(self, limit=5):
        """Get top gaining cryptocurrencies based on recent price changes"""
        currencies = self.env['crypto.currency'].search([('active', '=', True)])
        
        gainers = []
        for currency in currencies:
            if currency.price_change_24h > 0:
                gainers.append({
                    'currency_id': currency.id,
                    'symbol': currency.symbol,
                    'name': currency.name,
                    'current_price': currency.current_price,
                    'price_change_24h': currency.price_change_24h,
                    'formatted_price': currency.formatted_price,
                    'formatted_change': currency.formatted_change,
                })
        
        # Sort by price change percentage (descending)
        gainers.sort(key=lambda x: x['price_change_24h'], reverse=True)
        
        return gainers[:limit]
    
    @api.model
    def get_top_losers(self, limit=5):
        """Get top losing cryptocurrencies based on recent price changes"""
        currencies = self.env['crypto.currency'].search([('active', '=', True)])
        
        losers = []
        for currency in currencies:
            if currency.price_change_24h < 0:
                losers.append({
                    'currency_id': currency.id,
                    'symbol': currency.symbol,
                    'name': currency.name,
                    'current_price': currency.current_price,
                    'price_change_24h': currency.price_change_24h,
                    'formatted_price': currency.formatted_price,
                    'formatted_change': currency.formatted_change,
                })
        
        # Sort by price change percentage (ascending, most negative first)
        losers.sort(key=lambda x: x['price_change_24h'])
        
        return losers[:limit]