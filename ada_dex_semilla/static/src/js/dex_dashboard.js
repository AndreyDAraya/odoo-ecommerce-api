/** @odoo-module **/

import { registry } from "@web/core/registry";
import { Component, useState, onWillStart } from "@odoo/owl";
import { rpc } from "@web/core/network/rpc";

export class DexDashboard extends Component {
    setup() {
        this.wcProvider = null;
        this.wcModal = null;
        this.state = useState({
            isConnected: false,
            chainId: null,
            account: null,
            isLoading: true,
            error: null,
            
            // Stats
            avaxPrice: 0,
            semPrice: 0,
            marketCap: 0,
            circulatingSupply: 0,
            mintAvailability: 0,
            userBalance: 0,
            kycStatus: false,
            
            // Buy State
            activeTab: 'buy', // 'buy' | 'claim'
            buyMode: 'AVAX', // 'AVAX' | 'STABLE'
            selectedStablecoin: 'USDC', // 'USDC' | 'USDT'
            buyAmount: '',
            isBuying: false,
            isApproving: false,
            needsApproval: false,
            txHash: null,
            transactions: [],
            
            // Connect Modal
            showConnectModal: false,
            
            // Rewards State
            rewards: {
                AVAX: 0,
                USDC: 0,
                USDT: 0
            },
            isClaiming: false,
            
            // Error Modal
            showErrorModal: false,
            errorMessage: '',
            errorTitle: 'Error',
            
            // Transaction Details Modal
            showTxModal: false,
            selectedTx: null
        });
        
        // Bind methods to ensure 'this' context is preserved in callbacks
        this.switchBuyMode = this.switchBuyMode.bind(this);
        this.checkAllowance = this.checkAllowance.bind(this);
        this.buyTokens = this.buyTokens.bind(this);
        this.approveStablecoin = this.approveStablecoin.bind(this);
        this.connectWallet = this.connectWallet.bind(this);
        this.selectWallet = this.selectWallet.bind(this);
        this.closeConnectModal = this.closeConnectModal.bind(this);
        this.claimReward = this.claimReward.bind(this);
        this.disconnect = this.disconnect.bind(this);
        this.setMaxAmount = this.setMaxAmount.bind(this);
        this.getMaxSpendable = this.getMaxSpendable.bind(this);
        this.closeErrorModal = this.closeErrorModal.bind(this);
        this.copyAddress = this.copyAddress.bind(this);
        this.fetchTransactions = this.fetchTransactions.bind(this);
        this.openTxModal = this.openTxModal.bind(this);
        this.closeTxModal = this.closeTxModal.bind(this);
        
        this.config = null;
        this.provider = null;
        this.signer = null;
        this.contract = null;
        this.erc20Abi = null;

        onWillStart(async () => {
            if (!window.ethers) console.log("Waiting for ethers...");
            this.config = await rpc('/my/dex/config');
            this.erc20Abi = this.config.erc20Abi;
        });
    }
    
    // Centralized Error Handler
    handleError(e, title = "Error") {
        console.error(e);
        let msg = e.reason || e.message || "Ha ocurrido un error desconocido.";
        
        // Maps common Web3 errors to friendly Spanish messages
        if (e.code === 'ACTION_REJECTED' || (e.message && e.message.includes('user rejected'))) {
             msg = "Transacción cancelada por el usuario en la billetera.";
             title = "Operación Cancelada";
        } else if (e.code === 'INSUFFICIENT_FUNDS') {
             msg = "Fondos insuficientes para realizar la transacción + gas.";
             title = "Fondos Insuficientes";
        } else if (e.message && e.message.includes('insufficient funds')) {
             msg = "Fondos insuficientes para cubrir el costo del gas.";
             title = "Fondos Insuficientes";
        }
        
        this.state.errorTitle = title;
        this.state.errorMessage = msg;
        this.state.showErrorModal = true;
        this.state.isBuying = false;
        this.state.isApproving = false;
        this.state.isClaiming = false;
        this.state.isLoading = false;
    }
    
    closeErrorModal() {
        this.state.showErrorModal = false;
        this.state.errorMessage = '';
    }
    
    openTxModal(tx) {
        this.state.selectedTx = tx;
        this.state.showTxModal = true;
    }
    
    closeTxModal() {
        this.state.showTxModal = false;
        this.state.selectedTx = null;
    }

    async copyAddress(text) {
        try {
            await navigator.clipboard.writeText(text);
            this.state.copyFeedback = true;
            setTimeout(() => {
                this.state.copyFeedback = false;
            }, 2000);
        } catch (err) {
            console.error('Failed to copy: ', err);
        }
    }

    connectWallet() {
        this.state.showConnectModal = true;
    }
    
    closeConnectModal() {
        this.state.showConnectModal = false;
    }
    
    async selectWallet(walletType) {
        this.closeConnectModal();
        let providerObj = null;
        
        // Helper to find specific provider in multi-provider array (EIP-6963 support)
        const findProvider = (checkFn) => {
            if (window.ethereum?.providers) {
                return window.ethereum.providers.find(checkFn);
            }
            if (window.ethereum && checkFn(window.ethereum)) return window.ethereum;
            return null;
        };
        
        if (walletType === 'core') {
            // Priority: window.avalanche -> isAvalanche provider -> window.ethereum
            providerObj = window.avalanche || findProvider(p => p.isAvalanche) || window.ethereum;
        } else if (walletType === 'metamask') {
            // Priority: Pure MetaMask (isMetaMask && !isAvalanche) -> Any MetaMask -> window.ethereum
            // Core sets isMetaMask=true, so we must check !isAvalanche to find real MetaMask if both exist
            providerObj = findProvider(p => p.isMetaMask && !p.isAvalanche);
            
            if (!providerObj) {
                // Return to generic if pure not found (maybe only MetaMask is installed)
                 providerObj = findProvider(p => p.isMetaMask) || window.ethereum;
            }
        } else if (walletType === 'safepal') {
            providerObj = window.safepalProvider || findProvider(p => p.isSafePal) || window.ethereum;
        } else if (walletType === 'walletconnect') {
            return this._connectToWalletConnect();
        } else {
            providerObj = window.ethereum;
        }
        
        if (!providerObj) {
            return this.handleError(new Error("No se detectó ninguna billetera válida."), "No encontrado");
        }
        
        await this._connectToProvider(providerObj);
    }

    async _connectToWalletConnect() {
        if (this._wcInitializing) return;
        this._wcInitializing = true;
        
        try {
            this.state.error = null;
            
            // 1. Module Loading Check
            let WalletConnectProvider = window.EthereumProviderGlobal || window["@walletconnect/ethereum-provider"];
            let WalletConnectModal = window.WalletConnectModal;

            if (!WalletConnectProvider || !WalletConnectModal) {
                for (let i = 0; i < 20; i++) {
                    await new Promise(r => setTimeout(r, 100));
                    WalletConnectProvider = window.EthereumProviderGlobal || window["@walletconnect/ethereum-provider"];
                    WalletConnectModal = window.WalletConnectModal;
                    if (WalletConnectProvider && WalletConnectModal) break;
                }
            }
            
            if (!WalletConnectProvider || !WalletConnectModal) {
                this._wcInitializing = false;
                throw new Error("Librerías WalletConnect no cargadas. Espera y reintenta.");
            }

            // 2. Aggressive Storage Purge (Fixes Relay Decryption errors)
            // If we are not connected, clear all stale WC state from localStorage
            if (!this.wcProvider || !this.wcProvider.connected) {
                Object.keys(localStorage).forEach(key => {
                    if (key.startsWith('wc@2') || key.startsWith('walletconnect')) {
                        localStorage.removeItem(key);
                    }
                });
                this.wcProvider = null; 
            }

            // 3. Singleton Initialization
            if (!this.wcProvider) {
                const EthereumProviderClass = WalletConnectProvider.EthereumProvider || WalletConnectProvider;
                const projectId = this.config.wcProjectId || '4de303dbbf5c8cc5bc79470d73eb2950';

                this.wcModal = new WalletConnectModal({
                    projectId: projectId,
                    chains: [`eip155:${this.config.chainId}`],
                    themeMode: 'dark',
                });

                try {
                    this.wcProvider = await EthereumProviderClass.init({
                        projectId: projectId,
                        optionalChains: [this.config.chainId],
                        showQrModal: false, 
                        methods: ["eth_sendTransaction", "personal_sign", "eth_signTypedData_v4"],
                        events: ["chainChanged", "accountsChanged", "disconnect"],
                        metadata: {
                            name: "Semilla DEX",
                            description: "Semilla Token Exchange",
                            url: window.location.origin,
                            icons: [window.location.origin + "/favicon.ico"],
                        },
                        logger: 'error',
                    });
                } catch (initErr) {
                    if (initErr.message?.includes('3000') || initErr.message?.includes('Unauthorized')) {
                        throw new Error(`Dominio no autorizado (${window.location.hostname}). Por favor agrega este dominio a la lista permitida en el dashboard de WalletConnect (Reown) para el ProjectID configurado.`);
                    }
                    throw initErr;
                }

                // Wire events
                this.wcProvider.on("display_uri", (uri) => {
                    this.wcModal.openModal({ uri });
                });

                this.wcProvider.on("connect", () => {
                    this.wcModal.closeModal();
                    this.state.isConnected = true;
                });

                this.wcProvider.on("disconnect", () => {
                    this.wcModal.closeModal();
                    this.state.isConnected = false;
                    this.wcProvider = null;
                });
            }

            // 4. Connection Trigger
            try {
                await this.wcProvider.connect();
            } catch (connErr) {
                // If it fails with relay errors, nuke and suggest re-click
                if (connErr.message?.includes("No matching key") || connErr.message?.includes("expired")) {
                    this.wcProvider = null;
                    Object.keys(localStorage).forEach(k => (k.startsWith('wc@2') && localStorage.removeItem(k)));
                    throw new Error("Error de red. Por favor intenta de nuevo.");
                }
                throw connErr;
            }
            
            await this._connectToProvider(this.wcProvider);

        } catch (e) {
            console.error("WalletConnect Error:", e);
            if (e.code !== 4001) this.handleError(e, "Error WalletConnect");
        } finally {
            this._wcInitializing = false;
        }
    }

    async _connectToProvider(rawProvider) {
        try {
            this.state.error = null;
            
            // Safe request method wrapper
            const safeProvider = { 
                request: (...args) => rawProvider.request(...args)
            };

            const accounts = await safeProvider.request({ method: 'eth_requestAccounts' });

            // Use "any" network to prevent naive network detection errors
            this.provider = new ethers.providers.Web3Provider(rawProvider, "any");

            // Chain Check
            const chainIdHex = await safeProvider.request({ method: 'eth_chainId' });
            const currentChainId = typeof chainIdHex === 'string' ? parseInt(chainIdHex, 16) : chainIdHex;

            if (currentChainId !== this.config.chainId) {
                 try {
                    // Optimized chain switch for WalletConnect/Mobile compatibility
                    await safeProvider.request({
                        method: 'wallet_switchEthereumChain',
                        params: [{ chainId: ethers.utils.hexValue(this.config.chainId) }],
                    });
                } catch (switchError) {
                    // 4902: Chain not found in wallet, try to add it
                    if (switchError.code === 4902 || switchError.message?.includes('4902')) {
                        try {
                            await safeProvider.request({
                                method: 'wallet_addEthereumChain',
                                params: [{
                                    chainId: ethers.utils.hexValue(this.config.chainId),
                                    chainName: this.config.chainName,
                                    rpcUrls: [this.config.rpcUrl],
                                    nativeCurrency: { name: 'AVAX', symbol: 'AVAX', decimals: 18 },
                                    blockExplorerUrls: [this.config.blockExplorer]
                                }],
                            });
                        } catch (addError) {
                            if (currentChainId !== this.config.chainId) {
                                throw new Error(`Por favor cambia tu billetera a ${this.config.chainName}`);
                            }
                        }
                    } else if (currentChainId !== this.config.chainId) {
                        throw new Error(`Por favor cambia tu billetera a ${this.config.chainName}`);
                    }
                }
            }

            this.signer = this.provider.getSigner();
            this.state.account = accounts[0];

            const network = await this.provider.getNetwork();
            this.state.chainId = network.chainId;
            this.state.isConnected = true;

            this.contract = new ethers.Contract(
                this.config.contractAddress,
                this.config.abi,
                this.signer
            );

            await this.fetchData();

            // Event listeners
            if (rawProvider.on) {
                rawProvider.on('accountsChanged', (accs) => {
                    if(accs && accs.length > 0) {
                         this.state.account = accs[0];
                         this.fetchData();
                    } else {
                        this.state.isConnected = false;
                    }
                });
                
                rawProvider.on('chainChanged', (newId) => {
                    const cid = typeof newId === 'string' ? parseInt(newId, 16) : newId;
                    this.state.chainId = cid;
                    if (cid === this.config.chainId) {
                        this.fetchData();
                    }
                });
            }

        } catch (e) {
            console.error("Provider Connection Error:", e);
            // Don't show modal for user rejections or expected cancellations
            if (e.code === 4001 || e.message?.toLowerCase().includes('user rejected')) return;
            this.handleError(e, "Error de Conexión");
        }
    }
    
    async disconnect() {
        try {
            // 1. Terminate WalletConnect session if active
            if (this.wcProvider && this.wcProvider.connected) {
                await this.wcProvider.disconnect().catch(() => {});
            }
        } catch (e) {
            console.error("Error during manual disconnect:", e);
        }

        // 2. Clear instances
        this.wcProvider = null;
        this.provider = null;
        this.signer = null;
        this.contract = null;

        // 3. Reset Full State
        Object.assign(this.state, {
            isConnected: false,
            chainId: null,
            account: null,
            isLoading: false,
            error: null,
            
            // Stats Reset
            userBalance: 0,
            kycStatus: false,
            balanceAvax: 0,
            balanceUSDC: 0,
            balanceUSDT: 0,
            
            // Buy State Reset
            buyAmount: '',
            isBuying: false,
            isApproving: false,
            needsApproval: false,
            transactions: [],
            
            // Rewards Reset
            rewards: {
                AVAX: 0,
                USDC: 0,
                USDT: 0
            },
            isClaiming: false,
            
            // Modal/UI Clean-ups
            showConnectModal: false,
            showErrorModal: false,
            showTxModal: false
        });
        
        // Final LocalStorage cleanup for WalletConnect
        Object.keys(localStorage).forEach(key => {
            if (key.startsWith('wc@2') || key.startsWith('walletconnect')) {
                localStorage.removeItem(key);
            }
        });
    }

    async fetchRewards() {
        // Tokens to check for rewards
        const tokens = [
            { symbol: 'AVAX', addr: ethers.constants.AddressZero, decimals: 18 },
            { symbol: 'USDC', addr: this.config.usdcAddress, decimals: 6 },
            { symbol: 'USDT', addr: this.config.usdtAddress, decimals: 6 },
        ];
        
        for (const t of tokens) {
            try {
                // For native AVAX, some contracts use specific address or just 0x0
                // Assuming earned(token, account) works for all
                const earned = await this.contract.earned(t.addr, this.state.account);
                this.state.rewards[t.symbol] = parseFloat(ethers.utils.formatUnits(earned, t.decimals));
            } catch (err) {
                console.warn(`Failed to fetch reward for ${t.symbol}`, err);
                this.state.rewards[t.symbol] = 0;
            }
        }
    }

    async fetchData() {
        if (!this.contract) return;
        this.state.isLoading = true;

        try {
            // General Stats
            const [
                avaxPriceRaw,
                currentPriceRaw,
                totalSupplyRaw,
                semBalanceRaw,
                kycStatus,
                stage,
                avaxBalanceRaw
            ] = await Promise.all([
                this.contract.getAvaxPrice(),
                this.contract.getCurrentPrice(),
                this.contract.totalSupply(),
                this.contract.balanceOf(this.state.account),
                this.contract.hasCompletedKYC(this.state.account),
                this.contract.currentStage(),
                this.provider.getBalance(this.state.account)
            ]);

            this.state.avaxPrice = parseFloat(ethers.utils.formatUnits(avaxPriceRaw, 8));
            this.state.semPrice = parseFloat(currentPriceRaw.toString()) / 100;
            this.state.circulatingSupply = parseFloat(ethers.utils.formatEther(totalSupplyRaw));
            this.state.marketCap = this.state.circulatingSupply * this.state.semPrice;
            this.state.userBalance = parseFloat(ethers.utils.formatEther(semBalanceRaw));
            this.state.kycStatus = kycStatus;
            
            // User Wallet Balances
            this.state.balanceAvax = parseFloat(ethers.utils.formatEther(avaxBalanceRaw));
            
            // Check Stablecoin Balance if needed or just fetch all
            const usdcContract = new ethers.Contract(this.config.usdcAddress, this.erc20Abi, this.provider);
            const usdtContract = new ethers.Contract(this.config.usdtAddress, this.erc20Abi, this.provider);
            
            try {
                const [usdcBal, usdtBal] = await Promise.all([
                    usdcContract.balanceOf(this.state.account),
                    usdtContract.balanceOf(this.state.account)
                ]);
                this.state.balanceUSDC = parseFloat(ethers.utils.formatUnits(usdcBal, 6));
                this.state.balanceUSDT = parseFloat(ethers.utils.formatUnits(usdtBal, 6));
            } catch(e) {
                console.warn("Error fetching stable balances", e);
                this.state.balanceUSDC = 0;
                this.state.balanceUSDT = 0;
            }
            
            let maxTokensFunc = `STAGE_${stage}_MAX_TOKENS`;
            if (this.contract[maxTokensFunc]) {
                 const maxTokensRaw = await this.contract[maxTokensFunc]();
                 this.state.mintAvailability = parseFloat(ethers.utils.formatEther(maxTokensRaw));
            }

            // Fetch Rewards
            await this.fetchRewards();
            
            // Fetch History
            await this.fetchTransactions();

        } catch (e) {
            console.error("Error fetching data:", e);
            this.state.error = "Failed to load blockchain data.";
        } finally {
            this.state.isLoading = false;
        }
    }
    
    async fetchTransactions() {
        if (!this.state.account) return;
        try {
            const result = await rpc('/my/dex/transactions', { wallet_address: this.state.account });
            if (result.status === 'success') {
                this.state.transactions = result.transactions;
            }
        } catch (e) {
            console.warn("Error fetching transactions:", e);
        }
    }
    
    // Helper to get current buy mode balance
    get currentBuyBalance() {
        if (this.state.buyMode === 'AVAX') return this.state.balanceAvax;
        if (this.state.selectedStablecoin === 'USDC') return this.state.balanceUSDC;
        return this.state.balanceUSDT;
    }

    async checkAllowance() {
        if (this.state.buyMode !== 'STABLE' || !this.state.buyAmount) return;
        
        try {
            const tokenAddress = this.state.selectedStablecoin === 'USDC' ? this.config.usdcAddress : this.config.usdtAddress;
            const tokenContract = new ethers.Contract(tokenAddress, this.erc20Abi, this.signer);
            
            const amount = ethers.utils.parseUnits(this.state.buyAmount.toString(), 6); // 6 decimals for stablecoins
            const allowance = await tokenContract.allowance(this.state.account, this.config.contractAddress);
            
            this.state.needsApproval = allowance.lt(amount);
        } catch(e) { console.error("Allowance check error", e); }
    }
    
    async approveStablecoin() {
        this.state.isApproving = true;
        try {
            const tokenAddress = this.state.selectedStablecoin === 'USDC' ? this.config.usdcAddress : this.config.usdtAddress;
            const tokenContract = new ethers.Contract(tokenAddress, this.erc20Abi, this.signer);
            
            // Approve max to save gas in future
            const tx = await tokenContract.approve(this.config.contractAddress, ethers.constants.MaxUint256);
            await tx.wait();
            
            this.state.needsApproval = false;
        } catch (e) {
             this.handleError(e, "Error de Aprobación");
        } finally {
            this.state.isApproving = false;
        }
    }

    setMaxAmount() {
        let maxVal = 0;
        if (this.state.buyMode === 'AVAX') {
            // Leave 0.01 AVAX for gas
            // Logic: total_cost = input + (input * 0.02) = input * 1.02
            // input = (balance - gas) / 1.02
            const gasBuffer = 0.01; 
            const balanceSafe = Math.max(0, this.state.balanceAvax - gasBuffer);
            maxVal = balanceSafe / 1.02; 
        } else {
            if (this.state.selectedStablecoin === 'USDC') maxVal = this.state.balanceUSDC;
            else maxVal = this.state.balanceUSDT;
        }
        
        // Format to 6 decimals (stable) or 4 (avax) to avoid precision issues
        // Using 6 everywhere for consistency with existing inputs
        this.state.buyAmount = Math.max(0, maxVal).toFixed(6);
        
        if (this.state.buyMode === 'STABLE') {
            this.checkAllowance();
        }
    }
    
    getMaxSpendable() {
        if (this.state.buyMode === 'AVAX') {
            const gasBuffer = 0.01;
            const balanceSafe = Math.max(0, this.state.balanceAvax - gasBuffer);
            // Must match setMaxAmount logic so displayed value == value set in input
            return balanceSafe / 1.02;
        }
        if (this.state.selectedStablecoin === 'USDC') return this.state.balanceUSDC;
        return this.state.balanceUSDT;
    }
    
    // Calculation Helpers for UI
    get estimatedSEM() {
        const amount = parseFloat(this.state.buyAmount) || 0;
        if (amount <= 0 || !this.state.semPrice) return 0;
        
        let valueInUSD;
        if (this.state.buyMode === 'AVAX') {
            valueInUSD = amount * this.state.avaxPrice;
        } else {
            // Stablecoins are ~$1
            valueInUSD = amount * 1.0; 
        }
        
        const result = valueInUSD / this.state.semPrice;
        return isFinite(result) ? result : 0;
    }
    
    get transactionFee() {
        const amount = parseFloat(this.state.buyAmount) || 0;
        return amount * 0.02;
    }
    
    get totalPayable() {
        const amount = parseFloat(this.state.buyAmount) || 0;
        return amount * 1.02;
    }

    async buyTokens() {
        if (!this.state.buyAmount) return;
        this.state.isBuying = true;
        this.state.error = null;
        this.state.txHash = null;

        try {
            const val = parseFloat(this.state.buyAmount);
            if (isNaN(val) || val <= 0) throw new Error("Invalid amount");
            
            let tx;

            if (this.state.buyMode === 'AVAX') {
                // Buy with AVAX
                const fee = val * 0.02;
                const total = val + fee;
                const valueWei = ethers.utils.parseEther(total.toFixed(18)); // Ensure string for parsing
                tx = await this.contract.buyTokens({ value: valueWei });
                
            } else {
                // Buy with Stablecoin
                if (this.state.needsApproval) {
                    throw new Error("Please approve token first");
                }
                const tokenAddress = this.state.selectedStablecoin === 'USDC' ? this.config.usdcAddress : this.config.usdtAddress;
                // Use fixed 6 decimals for safe parsing
                const amountWei = ethers.utils.parseUnits(val.toFixed(6), 6);
                
                // Note: Fee logic might be internal to contract for transferFrom, strict check needed
                // Assuming amount passed is the amount to spend
                tx = await this.contract.buyTokensWithStableCoin(tokenAddress, amountWei);
            }

            await tx.wait();
            this.state.txHash = tx.hash;
            
            // Save to Backend
            try {
                const saveResult = await rpc('/my/dex/transaction/save', {
                    tx_hash: tx.hash,
                    amount_in: val,
                    currency_in: this.state.buyMode === 'AVAX' ? 'AVAX' : this.state.selectedStablecoin,
                    amount_out: this.estimatedSEM,
                    transaction_type: 'buy',
                    wallet_address: this.state.account
                });
                
                if (saveResult && saveResult.status === 'error') {
                     console.error("Backend Error:", saveResult.message);
                     // Don't throw to user, just log, as chain tx was success
                }
            } catch(saveErr) {
                console.warn("Error saving transaction history", saveErr);
            }

            this.state.buyAmount = '';
            await this.fetchData();

        } catch (e) {
             this.handleError(e, "Error de Compra");
        } finally {
            this.state.isBuying = false;
        }
    }
    
    async claimReward(tokenSymbol, tokenAddress) {
        this.state.isClaiming = true;
        try {
            const tx = await this.contract.claimRewards(tokenAddress);
            await tx.wait();
            
            // Save to Backend
            try {
                await rpc('/my/dex/transaction/save', {
                    tx_hash: tx.hash,
                    amount_in: 0,
                    currency_in: '-',
                    amount_out: this.state.rewards[tokenSymbol] || 0,
                    transaction_type: 'claim',
                    wallet_address: this.state.account
                });
            } catch(saveErr) {
                 console.warn("Error saving claim history", saveErr);
            }

            await this.fetchRewards();
        } catch (e) {
            this.handleError(e, "Error Reclamando Recompensas");
        } finally {
             this.state.isClaiming = false;
        }
    }
    
    // UI Helpers
    switchBuyMode(mode) {
        this.state.buyMode = mode;
        this.state.needsApproval = false;
        this.state.error = null;
        if(mode === 'STABLE') {
            this.checkAllowance(); // Re-check if switching back logic needed
        }
    }
    
    // Formatters
    formatCurrency(val) {
        if (typeof val !== 'number') return '$0.00';
        return val.toLocaleString('en-US', { style: 'currency', currency: 'USD' });
    }
    
    formatNumber(val, minDecimals = 2, maxDecimals = 6) {
        if (typeof val !== 'number') return '0.00';
        return val.toLocaleString('en-US', { 
            minimumFractionDigits: minDecimals, 
            maximumFractionDigits: Math.max(minDecimals, maxDecimals)
        });
    }
}

DexDashboard.template = "ada_dex_semilla.DexDashboard";

// Register as a public component to be auto-mounted by Odoo's public root
registry.category("public_components").add("ada_dex_semilla.DexDashboard", DexDashboard);
