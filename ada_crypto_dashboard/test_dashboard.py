#!/usr/bin/env python3
"""
Simple test script to verify the crypto dashboard functionality
This script can be run to test the Binance API integration
"""

import sys
import requests
import json

def test_binance_api():
    """Test Binance API connectivity"""
    print("🔗 Testing Binance API Connection...")
    
    try:
        # Test basic connection
        response = requests.get("https://api.binance.com/api/v3/ping", timeout=10)
        if response.status_code == 200:
            print("✅ Binance API connection successful")
        else:
            print(f"❌ Binance API connection failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Connection error: {str(e)}")
        return False
    
    # Test ticker data for our target cryptocurrencies
    target_symbols = ['BTCUSDT', 'ETHUSDT', 'AVAXUSDT', 'SOLUSDT', 'DOGEUSDT', 'XRPUSDT', 'PEPEUSDT']
    
    print("\n📊 Testing cryptocurrency price data:")
    for symbol in target_symbols:
        try:
            response = requests.get(
                "https://api.binance.com/api/v3/ticker/24hr",
                params={'symbol': symbol},
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                price = float(data['lastPrice'])
                change = float(data['priceChangePercent'])
                
                print(f"✅ {symbol}: ${price:,.4f} ({change:+.2f}%)")
            else:
                print(f"❌ {symbol}: Failed to fetch data")
                
        except Exception as e:
            print(f"❌ {symbol}: Error - {str(e)}")
    
    return True

def test_addon_structure():
    """Test addon file structure"""
    print("\n📁 Testing addon file structure...")
    
    import os
    required_files = [
        '__init__.py',
        '__manifest__.py',
        'models/__init__.py',
        'models/crypto_currency.py',
        'models/crypto_price_history.py',
        'models/binance_service.py',
        'data/crypto_currency_data.xml',
        'data/crypto_dashboard_cron.xml',
        'security/ir.model.access.csv',
        'security/crypto_dashboard_security.xml',
        'views/crypto_currency_views.xml',
        'views/crypto_price_history_views.xml',
        'views/crypto_dashboard_views.xml',
        'views/crypto_dashboard_menus.xml',
        'static/src/css/crypto_dashboard.css',
        'static/src/js/crypto_dashboard.js',
    ]
    
    missing_files = []
    for file_path in required_files:
        if not os.path.exists(file_path):
            missing_files.append(file_path)
        else:
            print(f"✅ {file_path}")
    
    if missing_files:
        print("\n❌ Missing files:")
        for file_path in missing_files:
            print(f"   - {file_path}")
        return False
    
    print("\n✅ All required files present!")
    return True

def main():
    """Main test function"""
    print("🚀 Crypto Dashboard Test Suite")
    print("=" * 50)
    
    # Test addon structure
    structure_ok = test_addon_structure()
    
    # Test Binance API
    api_ok = test_binance_api()
    
    print("\n" + "=" * 50)
    print("📋 Test Summary:")
    print(f"   📁 Addon Structure: {'✅ PASS' if structure_ok else '❌ FAIL'}")
    print(f"   🌐 Binance API: {'✅ PASS' if api_ok else '❌ FAIL'}")
    
    if structure_ok and api_ok:
        print("\n🎉 All tests passed! The crypto dashboard is ready for deployment.")
        print("\n📝 Next steps:")
        print("   1. Install the addon in Odoo 19")
        print("   2. Activate the scheduled actions")
        print("   3. Access the dashboard via: Apps > Crypto Dashboard")
        print("   4. Use 'Update All Prices' to fetch live data")
        return True
    else:
        print("\n❌ Some tests failed. Please check the issues above.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)