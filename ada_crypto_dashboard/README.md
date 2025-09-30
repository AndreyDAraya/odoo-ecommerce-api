# ADA Cryptocurrency Dashboard for Odoo 19

A simplified cryptocurrency price monitoring addon that integrates with Binance API.

## Installation

```bash
# 1. Copy to Odoo container
docker cp ada_crypto_dashboard/ odoo.innovationlab.cr-odoo:/mnt/extra-addons/

# 2. Install dependencies  
docker exec odoo.innovationlab.cr-odoo pip3 install requests

# 3. Restart Odoo
docker restart odoo.innovationlab.cr-odoo

# 4. Install addon via Odoo interface
# Apps > Search "ADA Cryptocurrency Dashboard" > Install
```

## Features

- ✅ **7 Cryptocurrencies**: BTC, ETH, AVAX, SOL, DOGE, XRP, PEPE
- ✅ **Binance API Integration**: Real-time price updates
- ✅ **Automated Updates**: Scheduled actions every 10 minutes
- ✅ **Standard Views**: List, form, and kanban views
- ✅ **Price History**: Historical price tracking
- ✅ **Manual Updates**: Server actions for immediate price refresh

## Usage

1. **Access**: Go to "ADA Crypto Dashboard" menu
2. **View Cryptocurrencies**: See live prices in kanban/list view
3. **Manual Update**: Use server actions to refresh prices
4. **Price History**: View historical price data

## Test Binance API

```bash
# Test connection
docker exec odoo.innovationlab.cr-odoo python3 -c "
import requests
response = requests.get('https://api.binance.com/api/v3/ticker/24hr?symbol=AVAXUSDT')
if response.status_code == 200:
    data = response.json()
    print(f'AVAX: \${float(data[\"lastPrice\"]):.4f}')
else:
    print('API connection failed')
"
```

## Architecture

- **Models**: `crypto.currency`, `crypto.price.history`, `binance.service`
- **Views**: Basic list/form/kanban views
- **Automation**: Scheduled price updates
- **API**: Binance public endpoints

Simple, functional, and compatible with Odoo 19.

---
**ADA Innovation Lab - Odoo 19 Compatible**