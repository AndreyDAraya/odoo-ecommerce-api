/** @odoo-module **/

import { registry } from "@web/core/registry";
import { Component } from "@odoo/owl";

/**
 * MetaMask Connector
 * Handles all MetaMask wallet interactions
 */
class MetaMaskConnector {
    constructor() {
        this.ethereum = window.ethereum;
        this.web3 = null;
        this.currentAccount = null;
        this.currentChainId = null;
        this.isConnected = false;
    }

    /**
     * Check if MetaMask is installed
     */
    isMetaMaskInstalled() {
        return typeof window.ethereum !== 'undefined' && window.ethereum.isMetaMask;
    }

    /**
     * Connect to MetaMask wallet
     */
    async connect() {
        if (!this.isMetaMaskInstalled()) {
            throw new Error('MetaMask is not installed. Please install MetaMask extension.');
        }

        try {
            // Request account access
            const accounts = await this.ethereum.request({ 
                method: 'eth_requestAccounts' 
            });
            
            this.currentAccount = accounts[0];
            
            // Get current chain ID
            this.currentChainId = await this.ethereum.request({ 
                method: 'eth_chainId' 
            });
            
            this.isConnected = true;
            
            // Setup event listeners
            this.setupEventListeners();
            
            return {
                address: this.currentAccount,
                chainId: parseInt(this.currentChainId, 16)
            };
        } catch (error) {
            console.error('Error connecting to MetaMask:', error);
            throw error;
        }
    }

    /**
     * Disconnect from MetaMask
     */
    disconnect() {
        this.currentAccount = null;
        this.currentChainId = null;
        this.isConnected = false;
        this.removeEventListeners();
    }

    /**
     * Get current account
     */
    async getCurrentAccount() {
        if (!this.isMetaMaskInstalled()) {
            return null;
        }

        try {
            const accounts = await this.ethereum.request({ 
                method: 'eth_accounts' 
            });
            return accounts[0] || null;
        } catch (error) {
            console.error('Error getting current account:', error);
            return null;
        }
    }

    /**
     * Get account balance
     */
    async getBalance(address) {
        if (!this.isMetaMaskInstalled()) {
            throw new Error('MetaMask is not installed');
        }

        try {
            const balance = await this.ethereum.request({
                method: 'eth_getBalance',
                params: [address, 'latest']
            });
            
            // Convert from Wei to Ether
            return parseInt(balance, 16) / 1e18;
        } catch (error) {
            console.error('Error getting balance:', error);
            throw error;
        }
    }

    /**
     * Send transaction
     */
    async sendTransaction(params) {
        if (!this.isMetaMaskInstalled()) {
            throw new Error('MetaMask is not installed');
        }

        if (!this.isConnected) {
            throw new Error('MetaMask is not connected');
        }

        try {
            const txHash = await this.ethereum.request({
                method: 'eth_sendTransaction',
                params: [params]
            });
            
            return txHash;
        } catch (error) {
            console.error('Error sending transaction:', error);
            throw error;
        }
    }

    /**
     * Sign message
     */
    async signMessage(message) {
        if (!this.isMetaMaskInstalled()) {
            throw new Error('MetaMask is not installed');
        }

        if (!this.currentAccount) {
            throw new Error('No account connected');
        }

        try {
            const signature = await this.ethereum.request({
                method: 'personal_sign',
                params: [message, this.currentAccount]
            });
            
            return signature;
        } catch (error) {
            console.error('Error signing message:', error);
            throw error;
        }
    }

    /**
     * Switch network
     */
    async switchNetwork(chainId) {
        if (!this.isMetaMaskInstalled()) {
            throw new Error('MetaMask is not installed');
        }

        try {
            await this.ethereum.request({
                method: 'wallet_switchEthereumChain',
                params: [{ chainId: `0x${chainId.toString(16)}` }]
            });
            
            this.currentChainId = `0x${chainId.toString(16)}`;
            return true;
        } catch (error) {
            // This error code indicates that the chain has not been added to MetaMask
            if (error.code === 4902) {
                throw new Error('Network not added to MetaMask. Please add it manually.');
            }
            console.error('Error switching network:', error);
            throw error;
        }
    }

    /**
     * Add network to MetaMask
     */
    async addNetwork(networkConfig) {
        if (!this.isMetaMaskInstalled()) {
            throw new Error('MetaMask is not installed');
        }

        try {
            await this.ethereum.request({
                method: 'wallet_addEthereumChain',
                params: [{
                    chainId: `0x${networkConfig.chainId.toString(16)}`,
                    chainName: networkConfig.name,
                    nativeCurrency: {
                        name: networkConfig.nativeCurrency.name,
                        symbol: networkConfig.nativeCurrency.symbol,
                        decimals: networkConfig.nativeCurrency.decimals
                    },
                    rpcUrls: [networkConfig.rpcUrl],
                    blockExplorerUrls: networkConfig.explorerUrl ? [networkConfig.explorerUrl] : null
                }]
            });
            
            return true;
        } catch (error) {
            console.error('Error adding network:', error);
            throw error;
        }
    }

    /**
     * Add token to MetaMask
     */
    async addToken(tokenConfig) {
        if (!this.isMetaMaskInstalled()) {
            throw new Error('MetaMask is not installed');
        }

        try {
            const wasAdded = await this.ethereum.request({
                method: 'wallet_watchAsset',
                params: {
                    type: 'ERC20',
                    options: {
                        address: tokenConfig.address,
                        symbol: tokenConfig.symbol,
                        decimals: tokenConfig.decimals,
                        image: tokenConfig.image || ''
                    }
                }
            });
            
            return wasAdded;
        } catch (error) {
            console.error('Error adding token:', error);
            throw error;
        }
    }

    /**
     * Setup event listeners for MetaMask events
     */
    setupEventListeners() {
        if (!this.ethereum) return;

        // Account changed
        this.ethereum.on('accountsChanged', (accounts) => {
            console.log('Accounts changed:', accounts);
            this.currentAccount = accounts[0] || null;
            
            // Trigger custom event
            window.dispatchEvent(new CustomEvent('metamask:accountsChanged', {
                detail: { accounts }
            }));
        });

        // Chain changed
        this.ethereum.on('chainChanged', (chainId) => {
            console.log('Chain changed:', chainId);
            this.currentChainId = chainId;
            
            // Trigger custom event
            window.dispatchEvent(new CustomEvent('metamask:chainChanged', {
                detail: { chainId: parseInt(chainId, 16) }
            }));
            
            // Reload page on chain change (recommended by MetaMask)
            window.location.reload();
        });

        // Disconnect
        this.ethereum.on('disconnect', (error) => {
            console.log('MetaMask disconnected:', error);
            this.disconnect();
            
            // Trigger custom event
            window.dispatchEvent(new CustomEvent('metamask:disconnect', {
                detail: { error }
            }));
        });
    }

    /**
     * Remove event listeners
     */
    removeEventListeners() {
        if (!this.ethereum) return;

        this.ethereum.removeAllListeners('accountsChanged');
        this.ethereum.removeAllListeners('chainChanged');
        this.ethereum.removeAllListeners('disconnect');
    }

    /**
     * Get transaction receipt
     */
    async getTransactionReceipt(txHash) {
        if (!this.isMetaMaskInstalled()) {
            throw new Error('MetaMask is not installed');
        }

        try {
            const receipt = await this.ethereum.request({
                method: 'eth_getTransactionReceipt',
                params: [txHash]
            });
            
            return receipt;
        } catch (error) {
            console.error('Error getting transaction receipt:', error);
            throw error;
        }
    }

    /**
     * Estimate gas for transaction
     */
    async estimateGas(params) {
        if (!this.isMetaMaskInstalled()) {
            throw new Error('MetaMask is not installed');
        }

        try {
            const gasEstimate = await this.ethereum.request({
                method: 'eth_estimateGas',
                params: [params]
            });
            
            return parseInt(gasEstimate, 16);
        } catch (error) {
            console.error('Error estimating gas:', error);
            throw error;
        }
    }

    /**
     * Get current gas price
     */
    async getGasPrice() {
        if (!this.isMetaMaskInstalled()) {
            throw new Error('MetaMask is not installed');
        }

        try {
            const gasPrice = await this.ethereum.request({
                method: 'eth_gasPrice'
            });
            
            // Convert to Gwei
            return parseInt(gasPrice, 16) / 1e9;
        } catch (error) {
            console.error('Error getting gas price:', error);
            throw error;
        }
    }
}

// Create singleton instance
const metamaskConnector = new MetaMaskConnector();

// Export for use in other modules
export default metamaskConnector;

// Also make it globally available
window.metamaskConnector = metamaskConnector;

console.log('MetaMask Connector loaded');
