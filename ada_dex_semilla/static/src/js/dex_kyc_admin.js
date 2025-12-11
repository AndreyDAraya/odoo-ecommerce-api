
document.addEventListener('DOMContentLoaded', async function () {
    console.log("KYC Admin Script Loaded");
    
    // Config
    const CONTRACT_ADDRESS = "0xe7B71093A3100C2A868A8E558683D1Eca291649E"; // Fuji Testnet
    const MINIMAL_ABI = [
        "function setKYCStatus(address user, bool status) external"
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
            log("Billetera conectada. Listo para firmar.", "success");
            
        } catch (err) {
            console.error(err);
            log("Error conectando billetera: " + err.message, "danger");
        }
    });

    // --- Sign Transaction ---
    btnSign.addEventListener('click', async () => {
        if (!contract) return;
        
        const isApprove = (targetAction === 'approve');
        log(`Iniciando transacción para ${isApprove ? 'APROBAR' : 'REVOCAR'} KYC... Por favor confirme en MetaMask.`, "warning");
        
        try {
            const tx = await contract.setKYCStatus(targetAddress, isApprove);
            log(`Transacción enviada: ${tx.hash}. Esperando confirmación...`, "info");
            
            await tx.wait();
            log("Transacción confirmada en Blockchain.", "success");
            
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
