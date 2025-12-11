/** @odoo-module **/

// Simple Vanilla JS implementation dependent on Ethers.js being loaded globally in the template
// as seen in other modules like dex_kyc_admin.js

document.addEventListener('DOMContentLoaded', async () => {
    
    // UI Elements
    const btnConnect = document.getElementById('btn-connect');
    const walletDisplay = document.getElementById('wallet-address-display');
    const walletContainer = document.getElementById('wallet-address-container');
    
    const inputAddress = document.getElementById('input-mnt-address');
    const inputAmount = document.getElementById('input-mnt-amount');
    
    const btnSimulate = document.getElementById('btn-simulate');
    const btnWrite = document.getElementById('btn-write');
    const actionArea = document.getElementById('action-area');
    
    const statusMessage = document.getElementById('status-message');
    const hiddenContractAddress = document.getElementById('contract-address');
    
    // State
    let provider = null;
    let signer = null;
    let contract = null;
    let userAddress = null;
    let dexConfig = null;

    // 1. Initialize
    async function init() {
        if (typeof window.ethereum === 'undefined') {
            showStatus('MetaMask is not installed!', 'danger');
            return;
        }
        
        // Fetch Config
        try {
            const response = await fetch('/my/dex/config', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ params: {} })
            });
            const result = await response.json();
            if (result.result) {
                dexConfig = result.result;
                console.log("DEX Config Loaded:", dexConfig);
            }
        } catch (e) {
            console.error("Failed to load config", e);
            showStatus("Failed to load DEX configuration.", 'danger');
        }

        btnConnect.addEventListener('click', connectWallet);
        btnSimulate.addEventListener('click', simulateMint);
        btnWrite.addEventListener('click', executeMint);
    }

    // 2. Connect Wallet
    async function connectWallet() {
        try {
            provider = new ethers.providers.Web3Provider(window.ethereum);
            await provider.send("eth_requestAccounts", []);
            signer = provider.getSigner();
            userAddress = await signer.getAddress();
            
            // UI Update
            walletDisplay.innerText = userAddress;
            walletContainer.classList.remove('d-none');
            btnConnect.classList.add('d-none');
            actionArea.classList.remove('d-none');
            
            // Init Contract
            if (dexConfig) {
                contract = new ethers.Contract(dexConfig.contractAddress, dexConfig.abi, signer);
            }
            
            showStatus("Wallet Connected", "success");
            
        } catch (e) {
            console.error(e);
            showStatus("Connection Failed: " + e.message, 'danger');
        }
    }

    // 3. Simulate Mint
    async function simulateMint() {
        if (!contract) return;
        
        const to = inputAddress.value;
        const amount = inputAmount.value;
        
        if (!to || !ethers.utils.isAddress(to)) {
            showStatus("Invalid Address", 'warning');
            return;
        }
        if (!amount || amount <= 0) {
            showStatus("Invalid Amount", 'warning');
            return;
        }

        try {
            showStatus("Simulating...", 'info');
            const amountWei = ethers.utils.parseEther(amount.toString());
            
            // Simulation using callStatic
            await contract.callStatic.mint(to, amountWei);
            
            showStatus("Simulation Successful! You can now Write.", 'success');
            btnWrite.disabled = false;
            
        } catch (e) {
            console.error(e);
            let reason = "Simulation Reverted";
            if (e.reason) reason += ": " + e.reason;
            else if (e.data && e.data.message) reason += ": " + e.data.message;
            
            showStatus(reason, 'danger');
            btnWrite.disabled = true;
        }
    }

    // 4. Execute Mint
    async function executeMint() {
         if (!contract) return;
        
        const to = inputAddress.value;
        const amount = inputAmount.value;
        
        try {
            showStatus("Waiting for confirmation...", 'info');
            const amountWei = ethers.utils.parseEther(amount.toString());
            
            const tx = await contract.mint(to, amountWei);
            showStatus(`Transaction sent! <a href="${dexConfig.blockExplorer}/tx/${tx.hash}" target="_blank" class="alert-link text-white">View on Explorer</a>`, 'success');
            
            // Save to Backend
            try {
                // Assuming 'rpc' is available globally or via Odoo's module system
                // If not, you might need to import it: const rpc = require('web.rpc');
                var saveResult = await rpc.query({
                    route: '/my/dex/transaction/save',
                    params: {
                        tx_hash: tx.hash,
                        amount_in: 0,
                        currency_in: '-',
                        amount_out: parseFloat(amount),
                        transaction_type: 'mint',
                        wallet_address: userAddress // Changed from currentAccount to userAddress
                    }
                });
                console.log("Mint transaction saved to backend.");
            } catch(err) {
                console.error("Failed to save transaction to backend", err);
            }

            // We could wait for receipt here, but usually just showing the hash is enough for admin tools
            btnWrite.disabled = true; // Prevent double submit
             
        } catch (e) {
             console.error(e);
            showStatus("Transaction Failed: " + (e.reason || e.message), 'danger');
        }
    }

    // Helper
    function showStatus(msg, type) {
        statusMessage.innerHTML = `<div class="alert alert-${type} border-0 shadow-sm">${msg}</div>`;
    }

    init();
});
