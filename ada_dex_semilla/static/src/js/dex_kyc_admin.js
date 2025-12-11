
document.addEventListener('DOMContentLoaded', async function () {
    console.log("KYC Admin Script Loaded");
    
    // Config
    const CONTRACT_ADDRESS = document.getElementById('contract-address').value;
    const MINIMAL_ABI = [
        {
            "inputs": [
                { "internalType": "address", "name": "user", "type": "address" },
                { "internalType": "bool", "name": "status", "type": "bool" }
            ],
            "name": "setKYCStatus",
            "outputs": [],
            "stateMutability": "nonpayable",
            "type": "function"
        },
        {
            "inputs": [],
            "name": "owner",
            "outputs": [{ "internalType": "address", "name": "", "type": "address" }],
            "stateMutability": "view",
            "type": "function"
        },
        {
            "inputs": [{ "internalType": "address", "name": "account", "type": "address" }],
            "name": "checkKYCStatus",
            "outputs": [{ "internalType": "bool", "name": "", "type": "bool" }],
            "stateMutability": "view",
            "type": "function"
        }
    ];
    
    // UI Elements
    const btnConnect = document.getElementById('btn-connect');
    const btnSign = document.getElementById('btn-sign');
    const statusMsg = document.getElementById('status-message');
    const walletDisplay = document.getElementById('wallet-address-display');
    const actionArea = document.getElementById('action-area');
    
    // Hidden Inputs
    const targetAddress = document.getElementById('kyc-address').value;
    const targetAction = document.getElementById('kyc-action').value;
    const kycId = document.getElementById('kyc-id').value;
    
    let provider = null;
    let signer = null;
    let contract = null;
    let userAddress = null;

    // --- Helpers ---
    function log(msg, type='info') {
        statusMsg.innerHTML = `<div class="alert alert-${type}">${msg}</div>`;
        console.log(`[KYC Admin] ${msg}`);
    }

    // --- Connect Wallet ---
    btnConnect.addEventListener('click', async () => {
        if (typeof window.ethereum === 'undefined') {
            log("MetaMask no detectado. Por favor instale MetaMask.", "danger");
            return;
        }
        
        try {
            provider = new ethers.providers.Web3Provider(window.ethereum);
            await provider.send("eth_requestAccounts", []);
            signer = provider.getSigner();
            userAddress = await signer.getAddress();
            
            walletDisplay.innerText = `Conectado: ${userAddress}`;
            btnConnect.classList.add('d-none');
            actionArea.classList.remove('d-none');
            
            contract = new ethers.Contract(CONTRACT_ADDRESS, MINIMAL_ABI, signer);
            log("Billetera conectada.", "success");
            
            // Validate Owner
            try {
                const contractOwner = await contract.owner();
                if (contractOwner.toLowerCase() !== userAddress.toLowerCase()) {
                    log(`⚠️ PRECAUCIÓN: No eres el Owner del contrato. Eres: ${userAddress}, Owner es: ${contractOwner}. La transacción fallará.`, "danger");
                    btnSign.disabled = true;
                } else {
                    log("✅ Verificado: Eres el Owner del contrato.", "success");
                    
                    // Check Current Status
                    const currentStatus = await contract.checkKYCStatus(targetAddress);
                    log(`Estado Actual en Blockchain para ${targetAddress}: ${currentStatus}`, "info");
                }
            } catch (e) {
                console.warn("No se pudo verificar el Owner (función puede no existir en este contrato).", e);
            }
            
        } catch (err) {
            console.error(err);
            log("Error conectando billetera: " + err.message, "danger");
        }
    });

    // --- Sign Transaction ---
    btnSign.addEventListener('click', async () => {
        if (!contract) return;
        
        const isApprove = (targetAction === 'approve');
        log(`Pre-Transacción - Acción: ${targetAction}, Enviar True/False: ${isApprove}`, "info");
        
        log(`Iniciando transacción para ${isApprove ? 'APROBAR' : 'REVOCAR'} KYC... Por favor confirme en MetaMask.`, "warning");
        
        try {
            const tx = await contract.setKYCStatus(targetAddress, isApprove);
            log(`Transacción enviada: ${tx.hash}. Esperando confirmación...`, "info");
            
            await tx.wait();
            log("Transacción confirmada en Blockchain.", "success");
            
            // Verify New Status
            try {
                const newStatus = await contract.checkKYCStatus(targetAddress);
                log(`Nuevo Estado en Blockchain: ${newStatus}`, newStatus === isApprove ? "success" : "danger");
                
                if (newStatus !== isApprove) {
                    log("⚠️ ALERTA: La transacción se confirmó pero el estado no cambió. Revisa los logs.", "danger");
                    return; // Don't update backend if chain failed logic
                }
            } catch(e) { console.warn("No pude verificar nuevo estado", e); }
            
            // Update Backend
            await updateBackend(kycId, isApprove, tx.hash);
            
        } catch (err) {
            console.error(err);
            log("Error en la transacción: " + (err.reason || err.message), "danger");
        }
    });

    // --- API Call ---
    async function updateBackend(id, status, hash) {
        log("Actualizando registro en Odoo...", "info");
        try {
            const response = await fetch('/my/dex/kyc/update', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    jsonrpc: "2.0",
                    method: "call",
                    params: {
                        kyc_id: id,
                        status: status,
                        tx_hash: hash
                    },
                    id: Math.floor(Math.random() * 1000)
                })
            });
            
            const result = await response.json();
            if (result.result && result.result.status === 'success') {
                log("¡Éxito! Registro actualizado. Redirigiendo...", "success");
                setTimeout(() => {
                    window.location.href = "/web#model=web3.dex.kyc&view_type=list";
                }, 2000);
            } else {
                log("Error actualizando Odoo: " + JSON.stringify(result), "danger");
            }
            
        } catch (err) {
            console.error(err);
            log("Error de conexión con Odoo", "danger");
        }
    }

});
