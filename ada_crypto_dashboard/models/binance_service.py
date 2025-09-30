from odoo import api, fields, models
from odoo.exceptions import UserError
import requests
import logging
import json

_logger = logging.getLogger(__name__)


class BinanceService(models.TransientModel):
    _name = 'binance.service'
    _description = 'Binance API Service'

    # Binance API Configuration
    BASE_URL = 'https://api.binance.com/api/v3'
    TICKER_24HR_ENDPOINT = '/ticker/24hr'
    PING_ENDPOINT = '/ping'
    
    @api.model
    def test_connection(self):
        """Test connection to Binance API"""
        try:
            url = f"{self.BASE_URL}{self.PING_ENDPOINT}"
            response = requests.get(url, timeout=10)
            
            if response.status_code == 200:
                _logger.info("Binance API connection test successful")
                return True
            else:
                _logger.error(f"Binance API connection failed with status: {response.status_code}")
                return False
                
        except requests.exceptions.RequestException as e:
            _logger.error(f"Binance API connection error: {str(e)}")
            return False
    
    @api.model
    def get_ticker_data(self, symbol=None):
        """Get 24hr ticker price change statistics"""
        try:
            url = f"{self.BASE_URL}{self.TICKER_24HR_ENDPOINT}"
            params = {}
            
            if symbol:
                params['symbol'] = symbol.upper()
            
            response = requests.get(url, params=params, timeout=30)
            
            if response.status_code == 200:
                data = response.json()
                _logger.info(f"Successfully fetched ticker data for {symbol or 'all symbols'}")
                return data
            else:
                _logger.error(f"Failed to fetch ticker data: HTTP {response.status_code}")
                return None
                
        except requests.exceptions.RequestException as e:
            _logger.error(f"Error fetching ticker data: {str(e)}")
            return None
        except json.JSONDecodeError as e:
            _logger.error(f"Error parsing ticker data JSON: {str(e)}")
            return None
    
    @api.model
    def update_single_currency_price(self, currency):
        """Update price for a single cryptocurrency"""
        if not currency or not currency.binance_symbol:
            _logger.error("Invalid currency or missing Binance symbol")
            return False
        
        try:
            ticker_data = self.get_ticker_data(currency.binance_symbol)
            
            if ticker_data and isinstance(ticker_data, dict):
                result = currency.update_price_data(ticker_data)
                if result:
                    _logger.info(f"Successfully updated price for {currency.symbol}")
                return result
            else:
                _logger.error(f"No valid ticker data received for {currency.symbol}")
                return False
                
        except Exception as e:
            _logger.error(f"Error updating price for {currency.symbol}: {str(e)}")
            return False
    
    @api.model
    def update_all_currency_prices(self):
        """Update prices for all active cryptocurrencies"""
        currencies = self.env['crypto.currency'].search([('active', '=', True)])
        
        if not currencies:
            _logger.warning("No active cryptocurrencies found to update")
            return {'success': 0, 'failed': 0, 'total': 0}
        
        # First test the connection
        if not self.test_connection():
            _logger.error("Binance API connection failed, skipping price update")
            return {'success': 0, 'failed': len(currencies), 'total': len(currencies)}
        
        success_count = 0
        failed_count = 0
        
        # Get all ticker data in one API call for efficiency
        all_ticker_data = self.get_ticker_data()
        
        if not all_ticker_data:
            _logger.error("Failed to fetch ticker data from Binance API")
            return {'success': 0, 'failed': len(currencies), 'total': len(currencies)}
        
        # Create a dictionary for quick lookup
        ticker_dict = {}
        if isinstance(all_ticker_data, list):
            ticker_dict = {ticker['symbol']: ticker for ticker in all_ticker_data}
        
        for currency in currencies:
            try:
                if currency.binance_symbol in ticker_dict:
                    ticker_data = ticker_dict[currency.binance_symbol]
                    result = currency.update_price_data(ticker_data)
                    
                    if result:
                        success_count += 1
                    else:
                        failed_count += 1
                else:
                    _logger.warning(f"No ticker data found for {currency.binance_symbol}")
                    failed_count += 1
                    
            except Exception as e:
                _logger.error(f"Error updating {currency.symbol}: {str(e)}")
                failed_count += 1
        
        total = len(currencies)
        _logger.info(f"Price update completed: {success_count} successful, {failed_count} failed out of {total}")
        
        return {
            'success': success_count,
            'failed': failed_count,
            'total': total
        }
    
    @api.model
    def get_supported_symbols(self):
        """Get list of supported trading pairs from Binance"""
        try:
            url = f"{self.BASE_URL}/exchangeInfo"
            response = requests.get(url, timeout=30)
            
            if response.status_code == 200:
                data = response.json()
                symbols = [symbol['symbol'] for symbol in data.get('symbols', []) 
                          if symbol['status'] == 'TRADING' and symbol['symbol'].endswith('USDT')]
                
                _logger.info(f"Retrieved {len(symbols)} supported USDT trading pairs")
                return sorted(symbols)
            else:
                _logger.error(f"Failed to fetch exchange info: HTTP {response.status_code}")
                return []
                
        except Exception as e:
            _logger.error(f"Error fetching supported symbols: {str(e)}")
            return []
    
    @api.model
    def validate_symbol(self, symbol):
        """Validate if a symbol is supported by Binance"""
        if not symbol:
            return False
        
        # Simple format check
        if not symbol.upper().endswith('USDT'):
            return False
        
        # Check against supported symbols (cached for performance)
        supported = self.get_supported_symbols()
        return symbol.upper() in supported
    
    @api.model
    def get_price_only(self, symbol):
        """Get only the current price for a symbol (lightweight call)"""
        try:
            url = f"{self.BASE_URL}/ticker/price"
            params = {'symbol': symbol.upper()}
            
            response = requests.get(url, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                return float(data.get('price', 0))
            else:
                _logger.error(f"Failed to fetch price for {symbol}: HTTP {response.status_code}")
                return None
                
        except Exception as e:
            _logger.error(f"Error fetching price for {symbol}: {str(e)}")
            return None
    
    @api.model
    def manual_update_all_prices(self):
        """Manual action to update all prices (for button/action)"""
        result = self.update_all_currency_prices()
        
        message = f"Price update completed: {result['success']} successful, {result['failed']} failed"
        
        if result['failed'] > 0:
            notification_type = 'warning'
        elif result['success'] > 0:
            notification_type = 'success'
        else:
            notification_type = 'info'
            message = "No currencies updated"
        
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'message': message,
                'type': notification_type,
            }
        }
    
    @api.model
    def create_default_currencies(self):
        """Create default cryptocurrency records with proper Binance symbols"""
        default_currencies = [
            {
                'name': 'Bitcoin',
                'symbol': 'BTC',
                'binance_symbol': 'BTCUSDT',
                'color': '#f7931a',
                'icon_url': 'https://cryptologos.cc/logos/bitcoin-btc-logo.png',
            },
            {
                'name': 'Ethereum',
                'symbol': 'ETH',
                'binance_symbol': 'ETHUSDT',
                'color': '#627eea',
                'icon_url': 'https://cryptologos.cc/logos/ethereum-eth-logo.png',
            },
            {
                'name': 'Avalanche',
                'symbol': 'AVAX',
                'binance_symbol': 'AVAXUSDT',
                'color': '#e84142',
                'icon_url': 'https://cryptologos.cc/logos/avalanche-avax-logo.png',
            },
            {
                'name': 'Solana',
                'symbol': 'SOL',
                'binance_symbol': 'SOLUSDT',
                'color': '#00d4aa',
                'icon_url': 'https://cryptologos.cc/logos/solana-sol-logo.png',
            },
            {
                'name': 'Dogecoin',
                'symbol': 'DOGE',
                'binance_symbol': 'DOGEUSDT',
                'color': '#c2a633',
                'icon_url': 'https://cryptologos.cc/logos/dogecoin-doge-logo.png',
            },
            {
                'name': 'XRP',
                'symbol': 'XRP',
                'binance_symbol': 'XRPUSDT',
                'color': '#23292f',
                'icon_url': 'https://cryptologos.cc/logos/xrp-xrp-logo.png',
            },
            {
                'name': 'Pepe',
                'symbol': 'PEPE',
                'binance_symbol': 'PEPEUSDT',
                'color': '#4caf50',
                'icon_url': 'https://cryptologos.cc/logos/pepe-pepe-logo.png',
            },
        ]
        
        created_currencies = []
        currency_model = self.env['crypto.currency']
        
        for currency_data in default_currencies:
            # Check if currency already exists
            existing = currency_model.search([
                ('symbol', '=', currency_data['symbol'])
            ])
            
            if not existing:
                try:
                    currency = currency_model.create(currency_data)
                    created_currencies.append(currency)
                    _logger.info(f"Created cryptocurrency: {currency_data['name']} ({currency_data['symbol']})")
                except Exception as e:
                    _logger.error(f"Error creating currency {currency_data['symbol']}: {str(e)}")
            else:
                _logger.info(f"Currency {currency_data['symbol']} already exists, skipping")
        
        return created_currencies