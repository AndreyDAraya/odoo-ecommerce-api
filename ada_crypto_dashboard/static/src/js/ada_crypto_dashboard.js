/** @odoo-module **/

import { Component, useState, onMounted, onWillUnmount } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";

export class CryptoDashboardWidget extends Component {
    static template = "crypto_dashboard.DashboardWidget";
    
    setup() {
        this.rpc = useService("rpc");
        this.notification = useService("notification");
        
        this.state = useState({
            currencies: [],
            loading: true,
            error: null,
            lastUpdate: null,
            autoRefresh: true,
        });
        
        this.refreshInterval = null;
        
        onMounted(() => {
            this.loadCurrencyData();
            this.setupAutoRefresh();
        });
        
        onWillUnmount(() => {
            if (this.refreshInterval) {
                clearInterval(this.refreshInterval);
            }
        });
    }
    
    async loadCurrencyData() {
        try {
            this.state.loading = true;
            this.state.error = null;
            
            const data = await this.rpc("/web/dataset/call_kw", {
                model: "crypto.currency",
                method: "get_dashboard_data",
                args: [],
                kwargs: {}
            });
            
            this.state.currencies = data;
            this.state.lastUpdate = new Date().toLocaleTimeString();
            
        } catch (error) {
            console.error("Error loading cryptocurrency data:", error);
            this.state.error = "Failed to load cryptocurrency data";
            this.notification.add("Failed to load cryptocurrency data", {
                type: "danger",
            });
        } finally {
            this.state.loading = false;
        }
    }
    
    setupAutoRefresh() {
        if (this.state.autoRefresh) {
            this.refreshInterval = setInterval(() => {
                this.loadCurrencyData();
            }, 60000); // Refresh every minute
        }
    }
    
    async onRefreshClick() {
        await this.loadCurrencyData();
        this.notification.add("Dashboard refreshed", {
            type: "success",
        });
    }
    
    async onUpdatePricesClick() {
        try {
            this.notification.add("Updating cryptocurrency prices...", {
                type: "info",
            });
            
            await this.rpc("/web/dataset/call_kw", {
                model: "binance.service",
                method: "update_all_currency_prices",
                args: [],
                kwargs: {}
            });
            
            // Reload data after update
            await this.loadCurrencyData();
            
            this.notification.add("Cryptocurrency prices updated successfully", {
                type: "success",
            });
            
        } catch (error) {
            console.error("Error updating prices:", error);
            this.notification.add("Failed to update cryptocurrency prices", {
                type: "danger",
            });
        }
    }
    
    toggleAutoRefresh() {
        this.state.autoRefresh = !this.state.autoRefresh;
        
        if (this.state.autoRefresh) {
            this.setupAutoRefresh();
            this.notification.add("Auto-refresh enabled", { type: "info" });
        } else {
            if (this.refreshInterval) {
                clearInterval(this.refreshInterval);
                this.refreshInterval = null;
            }
            this.notification.add("Auto-refresh disabled", { type: "info" });
        }
    }
    
    formatPrice(price) {
        if (!price) return "$0.00";
        
        if (price >= 1) {
            return `$${price.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;
        } else if (price >= 0.01) {
            return `$${price.toFixed(4)}`;
        } else {
            return `$${price.toFixed(8)}`;
        }
    }
    
    formatChange(change) {
        if (!change) return "0.00%";
        const sign = change > 0 ? "+" : "";
        return `${sign}${change.toFixed(2)}%`;
    }
    
    getChangeClass(change) {
        if (change > 0) return "price-up";
        if (change < 0) return "price-down";
        return "price-stable";
    }
    
    getTrendIcon(change) {
        if (change > 0.1) return "fa-arrow-up";
        if (change < -0.1) return "fa-arrow-down";
        return "fa-minus";
    }
}

// Price History Chart Component
export class CryptoPriceChart extends Component {
    static template = "crypto_dashboard.PriceChart";
    
    setup() {
        this.rpc = useService("rpc");
        this.state = useState({
            chartData: [],
            loading: true,
            selectedPeriod: "7d",
        });
        
        onMounted(() => {
            this.loadChartData();
        });
    }
    
    async loadChartData() {
        try {
            this.state.loading = true;
            
            const periodHours = {
                "1d": 24,
                "7d": 168,
                "30d": 720,
            };
            
            const hours = periodHours[this.state.selectedPeriod] || 168;
            
            const data = await this.rpc("/web/dataset/call_kw", {
                model: "crypto.price.history",
                method: "get_price_data_for_chart",
                args: [this.props.currencyId, hours],
                kwargs: {}
            });
            
            this.state.chartData = data;
            
        } catch (error) {
            console.error("Error loading chart data:", error);
        } finally {
            this.state.loading = false;
        }
    }
    
    async onPeriodChange(period) {
        this.state.selectedPeriod = period;
        await this.loadChartData();
    }
}

// Market Summary Component
export class CryptoMarketSummary extends Component {
    static template = "crypto_dashboard.MarketSummary";
    
    setup() {
        this.rpc = useService("rpc");
        this.state = useState({
            summary: {},
            loading: true,
        });
        
        onMounted(() => {
            this.loadSummaryData();
        });
    }
    
    async loadSummaryData() {
        try {
            this.state.loading = true;
            
            const currencies = await this.rpc("/web/dataset/call_kw", {
                model: "crypto.currency",
                method: "search_read",
                args: [[["active", "=", true]]],
                kwargs: {
                    fields: ["current_price", "price_change_24h", "market_cap", "last_update"]
                }
            });
            
            const totalMarketCap = currencies.reduce((sum, curr) => sum + (curr.market_cap || 0), 0);
            const avgChange = currencies.length > 0 
                ? currencies.reduce((sum, curr) => sum + (curr.price_change_24h || 0), 0) / currencies.length 
                : 0;
            
            const gainers = currencies.filter(c => c.price_change_24h > 0).length;
            const losers = currencies.filter(c => c.price_change_24h < 0).length;
            
            this.state.summary = {
                totalCurrencies: currencies.length,
                totalMarketCap: totalMarketCap,
                averageChange: avgChange,
                gainers: gainers,
                losers: losers,
                lastUpdate: currencies.length > 0 
                    ? Math.max(...currencies.map(c => new Date(c.last_update).getTime())) 
                    : null
            };
            
        } catch (error) {
            console.error("Error loading summary data:", error);
        } finally {
            this.state.loading = false;
        }
    }
    
    formatMarketCap(value) {
        if (value >= 1e12) return `$${(value / 1e12).toFixed(2)}T`;
        if (value >= 1e9) return `$${(value / 1e9).toFixed(2)}B`;
        if (value >= 1e6) return `$${(value / 1e6).toFixed(2)}M`;
        return `$${value.toLocaleString()}`;
    }
}

// Utility Functions
export const CryptoUtils = {
    formatPrice(price, decimals = 2) {
        if (!price || isNaN(price)) return "$0.00";
        
        if (price >= 1) {
            return new Intl.NumberFormat('en-US', {
                style: 'currency',
                currency: 'USD',
                minimumFractionDigits: decimals,
                maximumFractionDigits: decimals
            }).format(price);
        } else if (price >= 0.01) {
            return new Intl.NumberFormat('en-US', {
                style: 'currency',
                currency: 'USD',
                minimumFractionDigits: 4,
                maximumFractionDigits: 4
            }).format(price);
        } else {
            return new Intl.NumberFormat('en-US', {
                style: 'currency',
                currency: 'USD',
                minimumFractionDigits: 8,
                maximumFractionDigits: 8
            }).format(price);
        }
    },
    
    formatChange(change) {
        if (!change || isNaN(change)) return "0.00%";
        const sign = change > 0 ? "+" : "";
        return `${sign}${change.toFixed(2)}%`;
    },
    
    getChangeColor(change) {
        if (change > 0) return "#28a745";
        if (change < 0) return "#dc3545";
        return "#6c757d";
    },
    
    formatVolume(volume) {
        if (volume >= 1e9) return `${(volume / 1e9).toFixed(2)}B`;
        if (volume >= 1e6) return `${(volume / 1e6).toFixed(2)}M`;
        if (volume >= 1e3) return `${(volume / 1e3).toFixed(2)}K`;
        return volume.toFixed(2);
    },
    
    formatTimestamp(timestamp) {
        return new Date(timestamp).toLocaleString();
    },
    
    formatRelativeTime(timestamp) {
        const now = new Date();
        const time = new Date(timestamp);
        const diffMs = now - time;
        const diffMins = Math.floor(diffMs / 60000);
        const diffHours = Math.floor(diffMs / 3600000);
        const diffDays = Math.floor(diffMs / 86400000);
        
        if (diffMins < 1) return "Just now";
        if (diffMins < 60) return `${diffMins}m ago`;
        if (diffHours < 24) return `${diffHours}h ago`;
        return `${diffDays}d ago`;
    }
};

// Register components
registry.category("public_components").add("CryptoDashboardWidget", CryptoDashboardWidget);
registry.category("public_components").add("CryptoPriceChart", CryptoPriceChart);
registry.category("public_components").add("CryptoMarketSummary", CryptoMarketSummary);