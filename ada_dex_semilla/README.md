# ADA DEX Semilla - Web3 Connector

![Version](https://img.shields.io/badge/version-19.0.1.0.0-blue.svg)
![License](https://img.shields.io/badge/license-LGPL--3-green.svg)
![Odoo](https://img.shields.io/badge/Odoo-19.0-purple.svg)

Complete Web3 integration module for Odoo that enables seamless interaction with blockchain networks, MetaMask wallet, and smart contracts.

## 🚀 Features

### 🔗 Wallet Integration

- **MetaMask Connection**: One-click connection to MetaMask wallet
- **Multi-Wallet Support**: Manage multiple wallets per user
- **Real-time Balance**: Automatic balance updates from blockchain
- **Transaction History**: Complete transaction tracking and history
- **Wallet Verification**: Cryptographic signature verification for wallet ownership

### ⛓️ Blockchain Networks

- **Ethereum**: Mainnet and Sepolia Testnet
- **Avalanche**: C-Chain and Fuji Testnet
- **Polygon**: Mainnet and Mumbai Testnet
- **BSC**: BNB Smart Chain and Testnet
- **Custom Networks**: Add any EVM-compatible network
- **Network Switching**: Seamless network switching via MetaMask

### 📝 Smart Contracts

- **Deploy Contracts**: Deploy Solidity contracts directly from Odoo
- **Contract Interaction**: Call contract functions (read/write)
- **ABI Management**: Store and manage contract ABIs
- **Event Monitoring**: Track and log contract events
- **Contract Verification**: Link to block explorer for verification

### 💸 Transactions

- **Send Native Currency**: Transfer ETH, AVAX, MATIC, BNB
- **ERC-20 Transfers**: Send and receive tokens
- **Message Signing**: Sign messages for authentication
- **Gas Estimation**: Automatic gas price and limit estimation
- **Transaction Tracking**: Monitor transaction status and confirmations

### 📊 Dashboard & Reporting

- **Web3 Dashboard**: Real-time overview of wallets and transactions
- **Transaction Reports**: Detailed transaction analytics
- **Accounting Integration**: Link transactions to Odoo accounting
- **Notifications**: Real-time alerts for transaction events

## 📋 Requirements

### Odoo Version

- Odoo 19.0 or higher

### Python Dependencies

```bash
pip install web3==6.11.0
pip install eth-account==0.10.0
pip install eth-utils==2.3.0
```

### Browser Requirements

- MetaMask browser extension installed
- Modern browser with Web3 support (Chrome, Firefox, Brave, Edge)

## 🔧 Installation

### 1. Install Python Dependencies

```bash
# Navigate to your Odoo directory
cd /path/to/odoo

# Activate virtual environment (if using one)
source venv/bin/activate

# Install required packages
pip install web3 eth-account eth-utils
```

### 2. Install the Module

```bash
# Copy module to addons directory
cp -r ada_dex_semilla /path/to/odoo/addons/

# Or add to custom addons path in odoo.conf
addons_path = /path/to/odoo/addons,/path/to/custom/addons
```

### 3. Update Apps List

1. Go to Odoo Apps menu
2. Click "Update Apps List"
3. Search for "ADA DEX Semilla"
4. Click "Install"

### 4. Configure Permissions

Assign users to appropriate groups:

- **Web3 User**: Basic wallet and transaction access
- **Web3 Manager**: Contract management and all wallets
- **Web3 Administrator**: Full system configuration

## 🎯 Quick Start

### Connect MetaMask Wallet

1. Navigate to **Web3 → Wallets**
2. Click **"Connect MetaMask"**
3. Approve connection in MetaMask popup
4. Wallet will be automatically created and linked to your Odoo user

### Send a Transaction

1. Go to **Web3 → Wallets**
2. Select your wallet
3. Click **"Send Transaction"**
4. Enter recipient address and amount
5. Confirm in MetaMask

### Deploy a Smart Contract

1. Navigate to **Web3 → Smart Contracts**
2. Click **"Create"**
3. Enter contract details and ABI
4. Add bytecode for deployment
5. Click **"Deploy Contract"**
6. Confirm transaction in MetaMask

### Interact with Contract

1. Go to **Web3 → Smart Contracts**
2. Select deployed contract
3. Click **"Interact with Contract"**
4. Choose function to call
5. Enter parameters and execute

## 📖 Configuration

### Add Custom Network

1. Navigate to **Web3 → Configuration → Networks**
2. Click **"Create"**
3. Fill in network details:
   - Name: Network name
   - Chain ID: Unique chain identifier
   - RPC URL: HTTP RPC endpoint
   - Explorer URL: Block explorer URL
   - Native Currency: Symbol and decimals
4. Click **"Test Connection"** to verify
5. Save

### Add ERC-20 Token

1. Go to **Web3 → Configuration → Tokens**
2. Click **"Create"**
3. Enter token details:
   - Contract Address
   - Network
   - Symbol and Name
4. Click **"Fetch Token Info"** to auto-populate
5. Save

## 🔐 Security

### Best Practices

- **Never store private keys** in Odoo
- Always use MetaMask for transaction signing
- Verify contract addresses before interaction
- Test on testnets before mainnet deployment
- Enable two-factor authentication for Odoo users
- Regularly audit transaction logs

### Permissions

The module implements role-based access control:

| Permission         | User | Manager | Admin |
| ------------------ | ---- | ------- | ----- |
| View own wallets   | ✅   | ✅      | ✅    |
| View all wallets   | ❌   | ✅      | ✅    |
| Send transactions  | ✅   | ✅      | ✅    |
| Deploy contracts   | ❌   | ✅      | ✅    |
| Configure networks | ❌   | ❌      | ✅    |

## 🌐 Supported Networks

### Mainnet Networks

- **Ethereum Mainnet** (Chain ID: 1)
- **Avalanche C-Chain** (Chain ID: 43114)
- **Polygon Mainnet** (Chain ID: 137)
- **BNB Smart Chain** (Chain ID: 56)

### Testnet Networks

- **Ethereum Sepolia** (Chain ID: 11155111) - Default
- **Avalanche Fuji** (Chain ID: 43113)
- **Polygon Mumbai** (Chain ID: 80001)
- **BSC Testnet** (Chain ID: 97)

## 💡 Use Cases

### 1. Crypto Payments

Accept cryptocurrency payments in your e-commerce store integrated with Odoo.

### 2. Supply Chain Traceability

Track products on blockchain for transparency and authenticity verification.

### 3. NFT Marketplace

Manage NFT minting, sales, and royalties through Odoo.

### 4. DAO Integration

Implement on-chain governance and treasury management.

### 5. DeFi Operations

Integrate with DeFi protocols for staking, lending, and yield farming.

## 🐛 Troubleshooting

### MetaMask Not Detected

- Ensure MetaMask extension is installed
- Refresh the page
- Check browser console for errors

### Transaction Failed

- Check wallet has sufficient balance for gas
- Verify network is correct
- Increase gas limit if needed
- Check transaction on block explorer

### Connection Issues

- Verify RPC URL is accessible
- Test network connection
- Check firewall settings
- Try alternative RPC provider

## 📚 API Reference

### Python API

```python
# Get Web3 instance for a network
network = self.env['web3.network'].browse(network_id)
w3 = network.get_web3_instance()

# Get contract instance
contract = self.env['web3.contract'].browse(contract_id)
contract_instance = contract.get_contract_instance()

# Update wallet balance
wallet = self.env['web3.wallet'].browse(wallet_id)
wallet.action_update_balance()
```

### JavaScript API

```javascript
// Connect to MetaMask
const result = await metamaskConnector.connect();

// Send transaction
const txHash = await metamaskConnector.sendTransaction({
  from: "0x...",
  to: "0x...",
  value: "0x...",
});

// Sign message
const signature = await metamaskConnector.signMessage("Hello World");
```

## 🤝 Contributing

Contributions are welcome! Please follow these guidelines:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Write tests
5. Submit a pull request

## 📄 License

This module is licensed under LGPL-3.

## 👥 Authors

**ADA Innovation Lab**

- Website: https://ada.innovationlab.cr
- Email: info@innovationlab.cr

## 🙏 Acknowledgments

- Odoo Community
- Web3.py developers
- MetaMask team
- Ethereum Foundation
- Avalanche team

## 📞 Support

For support, please contact:

- Email: support@innovationlab.cr
- GitHub Issues: [Create an issue](https://github.com/Ada-Innovation-Lab/ada-dex-semilla/issues)

## 🗺️ Roadmap

### Version 1.1.0

- [ ] WalletConnect integration
- [ ] Hardware wallet support (Ledger, Trezor)
- [ ] Multi-signature wallets
- [ ] Token swap integration (Uniswap, PancakeSwap)

### Version 1.2.0

- [ ] NFT management and gallery
- [ ] IPFS integration
- [ ] Layer 2 support (Arbitrum, Optimism)
- [ ] Advanced analytics dashboard

### Version 2.0.0

- [ ] Cross-chain bridge integration
- [ ] DeFi protocol integrations
- [ ] DAO governance tools
- [ ] Mobile app support

## 📊 Statistics

- **Lines of Code**: ~3,000+
- **Models**: 5
- **Views**: 15+
- **JavaScript Components**: 3
- **Supported Networks**: 8+

---

**Made with ❤️ by ADA Innovation Lab**

_Empowering businesses with Web3 technology_
