/** @odoo-module **/

import { Component, useState, onWillStart, onMounted } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";
import { jsonrpc } from "@web/core/network/rpc_service";

class OtcMarket extends Component {
    static template = "ada_otc_market.OtcMarket";

    setup() {
        this.rpc = useService("rpc");
        
        this.state = useState({
            // Wallet
            walletConnected: false,
            walletAddress: "",
            walletAddressShort: "",
            
            // Config
            config: {
                buyPrice: 0.50,
                sellPrice: 0.85,
                marketPrice: 0.75,
                minTradeAmount: 100,
                maxTradeAmount: 100000,
                arbitratorWallet: "",
            },
            
            // Order Book
            orders: [],
            orderFilter: 'all',
            
            // My Data
            myOrders: [],
            myTrades: [],
            
            // New Order Form
            newOrderType: 'buy',
            newOrderAmount: 100,
            newOrderPrice: 0.75,
            
            // Arbitrator Quick Trade
            arbAmount: 100,
            
            // UI
            loading: false,
            toast: { show: false, message: "", type: "success" },
        });

        onWillStart(async () => {
            await this.loadConfig();
        });

        onMounted(() => {
            this.checkWalletConnection();
            this.loadOrderBook();
        });
    }

    // =========================================================
    // COMPUTED PROPERTIES
    // =========================================================

    get filteredOrders() {
        if (this.state.orderFilter === 'all') {
            return this.state.orders;
        }
        return this.state.orders.filter(o => o.order_type === this.state.orderFilter);
    }

    // =========================================================
    // API CALLS
    // =========================================================

    async loadConfig() {
        try {
            const result = await jsonrpc("/my/otc/config", {});
            this.state.config = {
                buyPrice: result.buyPrice || 0.50,
                sellPrice: result.sellPrice || 0.85,
                marketPrice: result.marketPrice || 0.75,
                minTradeAmount: result.minTradeAmount || 100,
                maxTradeAmount: result.maxTradeAmount || 100000,
                arbitratorWallet: result.arbitratorWallet || "",
            };
            // Set default price to market price
            this.state.newOrderPrice = this.state.config.marketPrice;
        } catch (error) {
            console.error("Error loading config:", error);
        }
    }

    async loadOrderBook() {
        try {
            const result = await jsonrpc("/my/otc/orders", { include_arbitrator: true });
            if (result.status === 'success') {
                this.state.orders = result.orders || [];
            }
        } catch (error) {
            console.error("Error loading order book:", error);
        }
    }

    async loadMyOrders() {
        try {
            const result = await jsonrpc("/my/otc/orders/my", {});
            if (result.status === 'success') {
                this.state.myOrders = result.orders || [];
            }
        } catch (error) {
            console.error("Error loading my orders:", error);
        }
    }

    async loadMyTrades() {
        try {
            const result = await jsonrpc("/my/otc/trades", {});
            if (result.status === 'success') {
                this.state.myTrades = result.trades || [];
            }
        } catch (error) {
            console.error("Error loading trades:", error);
        }
    }

    // =========================================================
    // WALLET CONNECTION
    // =========================================================

    async checkWalletConnection() {
        if (typeof window.ethereum !== 'undefined') {
            try {
                const accounts = await window.ethereum.request({ method: 'eth_accounts' });
                if (accounts.length > 0) {
                    this.setWalletConnected(accounts[0]);
                    this.loadMyOrders();
                    this.loadMyTrades();
                }
            } catch (error) {
                console.error("Error checking wallet:", error);
            }
        }
    }

    async connectWallet() {
        if (typeof window.ethereum === 'undefined') {
            this.showToast("Please install MetaMask or another Web3 wallet", "danger");
            return;
        }

        try {
            const accounts = await window.ethereum.request({ method: 'eth_requestAccounts' });
            if (accounts.length > 0) {
                this.setWalletConnected(accounts[0]);
                this.loadMyOrders();
                this.loadMyTrades();
                this.showToast("Wallet connected successfully!", "success");
            }
        } catch (error) {
            console.error("Error connecting wallet:", error);
            this.showToast("Failed to connect wallet", "danger");
        }
    }

    disconnectWallet() {
        this.state.walletConnected = false;
        this.state.walletAddress = "";
        this.state.walletAddressShort = "";
        this.state.myOrders = [];
        this.state.myTrades = [];
        this.showToast("Wallet disconnected", "info");
    }

    setWalletConnected(address) {
        this.state.walletConnected = true;
        this.state.walletAddress = address;
        this.state.walletAddressShort = address.slice(0, 6) + "..." + address.slice(-4);
    }

    // =========================================================
    // ORDER ACTIONS
    // =========================================================

    setOrderFilter(filter) {
        this.state.orderFilter = filter;
    }

    async createOrder() {
        if (!this.state.walletConnected) {
            this.showToast("Please connect your wallet first", "warning");
            return;
        }

        const { newOrderType, newOrderAmount, newOrderPrice, walletAddress } = this.state;

        if (newOrderAmount < this.state.config.minTradeAmount) {
            this.showToast(`Minimum amount is ${this.state.config.minTradeAmount} SEM`, "warning");
            return;
        }

        if (newOrderAmount > this.state.config.maxTradeAmount) {
            this.showToast(`Maximum amount is ${this.state.config.maxTradeAmount} SEM`, "warning");
            return;
        }

        this.state.loading = true;

        try {
            const result = await jsonrpc("/my/otc/order/create", {
                order_type: newOrderType,
                amount: newOrderAmount,
                price_usd: newOrderPrice,
                wallet_address: walletAddress,
            });

            if (result.status === 'success') {
                this.showToast(`Order ${result.order_name} created!`, "success");
                this.loadOrderBook();
                this.loadMyOrders();
                // Reset form
                this.state.newOrderAmount = 100;
            } else {
                this.showToast(result.message || "Failed to create order", "danger");
            }
        } catch (error) {
            console.error("Error creating order:", error);
            this.showToast("Failed to create order", "danger");
        } finally {
            this.state.loading = false;
        }
    }

    async cancelOrder(orderId) {
        try {
            const result = await jsonrpc("/my/otc/order/cancel", { order_id: orderId });
            if (result.status === 'success') {
                this.showToast("Order cancelled", "success");
                this.loadOrderBook();
                this.loadMyOrders();
            } else {
                this.showToast(result.message || "Failed to cancel order", "danger");
            }
        } catch (error) {
            console.error("Error cancelling order:", error);
            this.showToast("Failed to cancel order", "danger");
        }
    }

    async matchOrder(order) {
        if (!this.state.walletConnected) {
            this.showToast("Please connect your wallet first", "warning");
            return;
        }

        const amount = prompt(`Enter amount to match (max: ${order.amount.toFixed(2)} SEM):`, order.amount.toFixed(2));
        if (!amount) return;

        this.state.loading = true;

        try {
            const result = await jsonrpc("/my/otc/order/match", {
                order_id: order.id,
                amount: parseFloat(amount),
                wallet_address: this.state.walletAddress,
            });

            if (result.status === 'success') {
                this.showToast(`Trade ${result.trade_name} created! Amount: ${result.amount} SEM at $${result.price_usd}`, "success");
                this.loadOrderBook();
                this.loadMyOrders();
                this.loadMyTrades();
            } else {
                this.showToast(result.message || "Failed to match order", "danger");
            }
        } catch (error) {
            console.error("Error matching order:", error);
            this.showToast("Failed to match order", "danger");
        } finally {
            this.state.loading = false;
        }
    }

    // =========================================================
    // ARBITRATOR ACTIONS
    // =========================================================

    async buyFromArbitrator() {
        if (!this.state.walletConnected) {
            this.showToast("Please connect your wallet first", "warning");
            return;
        }

        this.state.loading = true;

        try {
            const result = await jsonrpc("/my/otc/arbitrator/buy", {
                amount: this.state.arbAmount,
                wallet_address: this.state.walletAddress,
            });

            if (result.status === 'success') {
                this.showToast(`Trade created! Buy ${result.amount} SEM at $${result.price_usd}`, "success");
                this.loadMyTrades();
            } else {
                this.showToast(result.message || "Failed to buy from arbitrator", "danger");
            }
        } catch (error) {
            console.error("Error buying from arbitrator:", error);
            this.showToast("Failed to buy from arbitrator", "danger");
        } finally {
            this.state.loading = false;
        }
    }

    async sellToArbitrator() {
        if (!this.state.walletConnected) {
            this.showToast("Please connect your wallet first", "warning");
            return;
        }

        this.state.loading = true;

        try {
            const result = await jsonrpc("/my/otc/arbitrator/sell", {
                amount: this.state.arbAmount,
                wallet_address: this.state.walletAddress,
            });

            if (result.status === 'success') {
                this.showToast(`Trade created! Sell ${result.amount} SEM at $${result.price_usd}`, "success");
                this.loadMyTrades();
            } else {
                this.showToast(result.message || "Failed to sell to arbitrator", "danger");
            }
        } catch (error) {
            console.error("Error selling to arbitrator:", error);
            this.showToast("Failed to sell to arbitrator", "danger");
        } finally {
            this.state.loading = false;
        }
    }

    // =========================================================
    // TRADE ACTIONS
    // =========================================================

    async confirmPayment(tradeId) {
        const txHash = prompt("Enter payment transaction hash (optional):");
        
        try {
            const result = await jsonrpc("/my/otc/trade/confirm_payment", {
                trade_id: tradeId,
                tx_hash: txHash,
            });

            if (result.status === 'success') {
                this.showToast("Payment confirmed!", "success");
                this.loadMyTrades();
            } else {
                this.showToast(result.message || "Failed to confirm payment", "danger");
            }
        } catch (error) {
            console.error("Error confirming payment:", error);
            this.showToast("Failed to confirm payment", "danger");
        }
    }

    async confirmTokens(tradeId) {
        const txHash = prompt("Enter token transfer transaction hash (optional):");
        
        try {
            const result = await jsonrpc("/my/otc/trade/confirm_tokens", {
                trade_id: tradeId,
                tx_hash: txHash,
            });

            if (result.status === 'success') {
                this.showToast("Token transfer confirmed!", "success");
                this.loadMyTrades();
            } else {
                this.showToast(result.message || "Failed to confirm tokens", "danger");
            }
        } catch (error) {
            console.error("Error confirming tokens:", error);
            this.showToast("Failed to confirm tokens", "danger");
        }
    }

    async completeTrade(tradeId) {
        try {
            const result = await jsonrpc("/my/otc/trade/complete", { trade_id: tradeId });

            if (result.status === 'success') {
                this.showToast("Trade completed successfully!", "success");
                this.loadMyTrades();
            } else {
                this.showToast(result.message || "Failed to complete trade", "danger");
            }
        } catch (error) {
            console.error("Error completing trade:", error);
            this.showToast("Failed to complete trade", "danger");
        }
    }

    // =========================================================
    // UI HELPERS
    // =========================================================

    showToast(message, type = "success") {
        this.state.toast = { show: true, message, type };
        setTimeout(() => this.hideToast(), 4000);
    }

    hideToast() {
        this.state.toast.show = false;
    }
}

// Register the component
registry.category("public_components").add("ada_otc_market.OtcMarket", OtcMarket);

export default OtcMarket;
