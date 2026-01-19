# OTC Market - Semilla Token

## Overview

OTC Market module for **SEM token** (ERC20 on Avalanche) trading in Odoo 19.

**Features:**

- 📋 **Order Book** - Create buy/sell orders at custom prices
- 🤝 **P2P Trading** - Match orders with other users
- 🏦 **Arbitrator** - Market-maker with fixed prices (buy: $0.50, sell: $0.85)
- 🔐 **KYC Required** - Only verified users can trade

---

## Module Structure

```
ada_otc_market/
├── models/
│   ├── otc_order.py         # Buy/sell orders
│   ├── otc_trade.py         # Trade records
│   └── res_config_settings.py
├── controllers/
│   └── otc_controller.py    # API endpoints
├── views/                   # Backend & portal views
├── security/                # Groups & access rules
├── static/src/              # Frontend (OWL component)
└── data/                    # Sequences & config
```

---

## Installation

1. Copy `ada_otc_market` to your Odoo addons path
2. Update Apps List: **Apps → Update Apps List**
3. Install: Search for "OTC Market" and install

**Dependencies:** `ada_dex_semilla` (for KYC and Web3 libs)

---

## Configuration

Go to **OTC Market → Configuration → Settings**:

| Setting           | Description                 | Default           |
| ----------------- | --------------------------- | ----------------- |
| Arbitrator Wallet | Market-maker wallet address | -                 |
| Buy Price         | Price arbitrator buys at    | $0.50             |
| Sell Price        | Price arbitrator sells at   | $0.85             |
| Market Price      | Reference price             | $0.75             |
| Min/Max Trade     | Trading limits              | 100 / 100,000 SEM |

---

## User Flow

### 1. Connect Wallet

Users connect MetaMask from the OTC dashboard (`/my/otc`).

### 2. Create Order

- Select **Buy** or **Sell**
- Enter amount and price
- Order appears in Order Book

### 3. Match Order

- Browse Order Book
- Click **Match** on any order
- Trade is created

### 4. Complete Trade

```
Pending → Payment Sent → Tokens Sent → Completed
```

Both parties confirm their side of the trade.

---

## Arbitrator Trading

Users can trade directly with the arbitrator at fixed prices:

| Action                  | Price | Description       |
| ----------------------- | ----- | ----------------- |
| **Buy from Arbitrator** | $0.85 | User receives SEM |
| **Sell to Arbitrator**  | $0.50 | User sends SEM    |

---

## API Endpoints

| Route                     | Method | Description         |
| ------------------------- | ------ | ------------------- |
| `/my/otc`                 | GET    | OTC Dashboard       |
| `/my/otc/config`          | JSON   | Get configuration   |
| `/my/otc/orders`          | JSON   | Get order book      |
| `/my/otc/order/create`    | JSON   | Create order        |
| `/my/otc/order/match`     | JSON   | Match order         |
| `/my/otc/arbitrator/buy`  | JSON   | Buy from arbitrator |
| `/my/otc/arbitrator/sell` | JSON   | Sell to arbitrator  |

---

## Security Groups

| Group              | Permissions                     |
| ------------------ | ------------------------------- |
| **OTC Trader**     | Create orders, execute trades   |
| **OTC Arbitrator** | Market-maker privileges         |
| **OTC Manager**    | Full access, dispute resolution |

---

## Technical Notes

- **Escrow Model**: Off-chain (Odoo-managed), not smart contract
- **KYC Integration**: Uses `web3.dex.kyc` from `ada_dex_semilla`
- **Frontend**: OWL component with ethers.js for wallet
- **Network**: Avalanche C-Chain (mainnet/testnet configurable)

---

## Price Spread Example

```
Market Price:  $0.75
Arbitrator:
  - Buys at:   $0.50 (33% discount)
  - Sells at:  $0.85 (13% premium)
  - Spread:    $0.35 per token
```

---

_ADA Innovation Lab - 2026_
