# ADA DEX Semilla - Guía de Instalación Rápida

## 🚀 Instalación en 5 Pasos

### 1. Instalar Dependencias Python

```bash
cd /Users/andreydaraya/Documents/IL/SEMILLA/odoo_addons_custom/ada_dex_semilla
chmod +x install_dependencies.sh
./install_dependencies.sh
```

O manualmente:

```bash
pip install web3==6.11.0 eth-account==0.10.0 eth-utils==2.3.0
```

### 2. Reiniciar Odoo

```bash
cd /Users/andreydaraya/Documents/IL/SEMILLA
./run.sh
```

### 3. Actualizar Lista de Aplicaciones

1. Ir a **Apps** en Odoo
2. Click en **⋮** (menú)
3. Seleccionar **Update Apps List**
4. Confirmar

### 4. Instalar el Módulo

1. Buscar "ADA DEX Semilla" o "Web3"
2. Click en **Install**
3. Esperar a que termine la instalación

### 5. Instalar MetaMask

Si no tienes MetaMask instalado:

- Chrome: https://chrome.google.com/webstore/detail/metamask/nkbihfbeogaeaoehlefnkodbefgpgknn
- Firefox: https://addons.mozilla.org/en-US/firefox/addon/ether-metamask/
- Brave: Ya viene integrado

## 🎯 Primer Uso

### Conectar Wallet

1. Ir a **Web3 → Wallets**
2. Click en **Create** (o botón "Connect MetaMask" si está disponible)
3. Llenar los datos:
   - **Name**: Mi Wallet Principal
   - **Address**: Tu dirección de MetaMask (0x...)
   - **Network**: Seleccionar red (ej: Avalanche Fuji Testnet)
   - **Wallet Type**: MetaMask
4. Guardar
5. Click en **Update Balance** para obtener el balance actual

### Enviar Transacción de Prueba

1. Asegúrate de tener fondos en testnet:
   - **Avalanche Fuji**: https://faucet.avax.network/
   - **Ethereum Sepolia**: https://sepoliafaucet.com/
2. Ir a tu wallet
3. Click en **Send Transaction**
4. Ingresar:
   - **To Address**: Dirección destino
   - **Amount**: Cantidad a enviar
5. Confirmar en MetaMask

## 🔧 Configuración Recomendada

### Para Desarrollo/Testing

Usar **Avalanche Fuji Testnet**:

- ✅ Gratis (faucet disponible)
- ✅ Rápido (2 segundos)
- ✅ Fees muy bajos
- ✅ Compatible con Ethereum (EVM)

### Para Producción

Usar **Avalanche C-Chain**:

- ✅ Fees bajos (~$0.01)
- ✅ Rápido (2 segundos)
- ✅ Alta capacidad
- ✅ Compatible con Ethereum

## 📊 Estructura del Módulo

```
ada_dex_semilla/
├── models/              # Modelos de datos
│   ├── web3_network.py     # Redes blockchain
│   ├── web3_wallet.py      # Wallets
│   ├── web3_contract.py    # Smart contracts
│   ├── web3_transaction.py # Transacciones
│   └── web3_token.py       # Tokens ERC-20
├── views/               # Vistas XML
├── static/              # JavaScript y CSS
│   ├── src/js/
│   │   └── metamask_connector.js  # Integración MetaMask
│   └── src/css/
│       └── web3_styles.css        # Estilos
├── security/            # Permisos y grupos
├── data/                # Datos iniciales
│   ├── web3_network_data.xml  # Redes pre-configuradas
│   └── web3_token_data.xml    # Tokens populares
├── wizard/              # Wizards
├── controllers/         # Controladores HTTP
└── README.md           # Documentación completa
```

## 🌐 Redes Pre-configuradas

El módulo viene con estas redes ya configuradas:

### Testnets (Recomendado para empezar)

- ✅ **Ethereum Sepolia** (Chain ID: 11155111) - Default
- ✅ **Avalanche Fuji** (Chain ID: 43113)
- ✅ **Polygon Mumbai** (Chain ID: 80001)
- ✅ **BSC Testnet** (Chain ID: 97)

### Mainnets

- **Ethereum Mainnet** (Chain ID: 1)
- **Avalanche C-Chain** (Chain ID: 43114)
- **Polygon Mainnet** (Chain ID: 137)
- **BNB Smart Chain** (Chain ID: 56)

## 🔐 Seguridad

### ⚠️ IMPORTANTE

- ❌ **NUNCA** almacenes claves privadas en Odoo
- ✅ Usa MetaMask para firmar transacciones
- ✅ Prueba primero en testnet
- ✅ Verifica direcciones antes de enviar
- ✅ Usa autenticación de dos factores en Odoo

### Permisos de Usuario

Asignar usuarios a grupos:

- **Web3 User**: Usuarios normales (gestionar sus wallets)
- **Web3 Manager**: Gerentes (ver todas las wallets, contratos)
- **Web3 Administrator**: Administradores (configurar redes)

## 🐛 Solución de Problemas

### Error: "Web3 library not installed"

```bash
pip install web3==6.11.0
# Reiniciar Odoo
```

### Error: "MetaMask is not installed"

- Instalar extensión de MetaMask
- Refrescar la página
- Verificar que MetaMask esté desbloqueado

### Error: "Cannot connect to network"

- Verificar URL de RPC en configuración de red
- Probar con RPC alternativo
- Verificar conexión a internet

### Transacción Fallida

- Verificar balance suficiente para gas
- Aumentar gas limit
- Verificar red correcta en MetaMask

## 📚 Recursos Adicionales

### Documentación

- [README Completo](./README.md)
- [Odoo Developer Docs](https://www.odoo.com/documentation/19.0/developer.html)
- [Web3.py Docs](https://web3py.readthedocs.io/)
- [MetaMask Docs](https://docs.metamask.io/)

### Faucets (Testnet Gratis)

- **Avalanche Fuji**: https://faucet.avax.network/
- **Ethereum Sepolia**: https://sepoliafaucet.com/
- **Polygon Mumbai**: https://faucet.polygon.technology/
- **BSC Testnet**: https://testnet.bnbchain.org/faucet-smart

### Block Explorers

- **Avalanche**: https://snowtrace.io
- **Ethereum**: https://etherscan.io
- **Polygon**: https://polygonscan.com
- **BSC**: https://bscscan.com

## 💡 Casos de Uso

### 1. Pagos con Crypto

Acepta pagos en ETH, AVAX, USDT, USDC en tu tienda Odoo.

### 2. Trazabilidad de Productos

Registra productos en blockchain para autenticidad.

### 3. NFTs

Gestiona colecciones de NFTs desde Odoo.

### 4. DeFi

Integra con protocolos DeFi para staking, lending.

## 📞 Soporte

- **Email**: support@innovationlab.cr
- **Website**: https://ada.innovationlab.cr
- **GitHub**: https://github.com/Ada-Innovation-Lab

## 🎉 ¡Listo!

Ya puedes empezar a usar Web3 en Odoo. Comienza conectando tu wallet de MetaMask y explorando las funcionalidades.

---

**Desarrollado con ❤️ por ADA Innovation Lab**
