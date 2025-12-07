// Global function for investment selection
window.selectInvestment = function (value) {
    const cards = document.querySelectorAll('.investment-card');
    cards.forEach(c => c.classList.remove('selected'));
    const card = document.querySelector(`input[name="investment_type"][value="${value}"]`).closest('.investment-card');
    if (card) card.classList.add('selected');
    const radio = document.querySelector(`input[name="investment_type"][value="${value}"]`);
    if (radio) {
        radio.checked = true;
        radio.dispatchEvent(new Event('change'));
    }
    const hidden = document.getElementById('investment_type_hidden');
    if (hidden) hidden.value = value;
    toggleNextInvestmentType();
};

// Function to generate unique ID
function generateId() {
    return Math.random().toString(36).substr(2, 9);
}

// Function to create UBO entry recursively
function createUBOEntry(data = {}, level = 0, parentId = null) {
    const uniqueId = generateId();
    const uboDiv = document.createElement('div');
    uboDiv.className = `ubo-entry mb-4 border p-3 rounded level-${level}`;
    uboDiv.style.marginLeft = `${level * 20}px`;
    if (level > 0) {
        uboDiv.style.borderColor = '#6c757d'; // Distinct border for children
        uboDiv.style.backgroundColor = '#f8f9fa';
    }
    uboDiv.setAttribute('data-id', uniqueId);
    uboDiv.setAttribute('data-level', level);

    const isCompany = data.is_company || false;
    const name = data.name || '';
    const email = data.email || '';
    const percentage = data.percentage || '';

    let content = `
        <div class="d-flex justify-content-between align-items-center mb-3">
            <h6 class="mb-0">${level === 0 ? 'Beneficiario Final (UBO)' : 'Beneficiario (Accionista)'}</h6>
            <button type="button" class="btn btn-sm btn-danger remove-ubo" onclick="removeUBO(this)">Remove</button>
        </div>
        <div class="row">
            <div class="col-md-6 mb-3">
                <label class="form-label">Type</label>
                <select class="form-select ubo-type" onchange="toggleUBOType(this)">
                    <option value="individual" ${!isCompany ? 'selected' : ''}>Individual</option>
                    <option value="company" ${isCompany ? 'selected' : ''}>Company</option>
                </select>
            </div>
            <div class="col-md-6 mb-3">
                 <label class="form-label">Ownership Percentage *</label>
                 <input type="number" class="form-control ubo-percentage" value="${percentage}" min="0" max="100" required="required"/>
            </div>
        </div>
        <div class="mb-3">
            <label class="form-label">Full Name / Company Name *</label>
            <input type="text" class="form-control ubo-name" value="${name}" required="required"/>
        </div>
        <div class="mb-3 ubo-email-group" style="${isCompany ? 'display:none' : ''}">
            <label class="form-label">Email *</label>
            <input type="email" class="form-control ubo-email" value="${email}" ${!isCompany ? 'required="required"' : ''}/>
        </div>
        
        <div class="children-section" style="${isCompany ? 'display:block' : 'display:none'}">
            <h6 class="mt-4 mb-2 text-muted">Beneficiaries (Shareholders) of this Company</h6>
            <div class="children-container"></div>
            <button type="button" class="btn btn-sm btn-outline-primary mt-2" onclick="addChildUBO(this)">
                + Add Beneficiary
            </button>
        </div>
    `;

    uboDiv.innerHTML = content;

    // If there are children in data, render them
    if (data.children && data.children.length > 0) {
        const childrenContainer = uboDiv.querySelector('.children-container');
        data.children.forEach(child => {
            childrenContainer.appendChild(createUBOEntry(child, level + 1, uniqueId));
        });
    }

    return uboDiv;
}

// Global functions for UBO interactions
window.toggleUBOType = function(selectElem) {
    const uboEntry = selectElem.closest('.ubo-entry');
    const type = selectElem.value;
    const emailGroup = uboEntry.querySelector('.ubo-email-group');
    const emailInput = uboEntry.querySelector('.ubo-email');
    const childrenSection = uboEntry.querySelector('.children-section');

    if (type === 'company') {
        emailGroup.style.display = 'none';
        emailInput.required = false;
        childrenSection.style.display = 'block';
    } else {
        emailGroup.style.display = 'block';
        emailInput.required = true;
        childrenSection.style.display = 'none';
        // Optional: warn if children exist before hiding/removing?
        // For now, simpler is creating new or editing.
    }
};

window.removeUBO = function(btn) {
    const uboEntry = btn.closest('.ubo-entry');
    uboEntry.remove();
};

window.addChildUBO = function(btn) {
    const childrenContainer = btn.previousElementSibling; // .children-container
    const parentEntry = btn.closest('.ubo-entry');
    const parentLevel = parseInt(parentEntry.getAttribute('data-level'));
    
    const newChild = createUBOEntry({}, parentLevel + 1);
    childrenContainer.appendChild(newChild);
};


// Function to add root UBO
function addUBO(data = {}) {
    const container = document.getElementById('ubo-container');
    if (!container) return;
    const uboEntry = createUBOEntry(data, 0);
    container.appendChild(uboEntry);
}

// Function to remove UBO (legacy signature support if called from elsewhere, though we changed the onclick)
function removeUBO(index) {
     // This function is now replaced by window.removeUBO with button reference.
     // If legacy code calls with index, it might fail. Only createUBOEntry used the index before.
     // I replaced it in the onclick.
}


// Function to toggle fields based on investment type
function toggleInvestmentType() {
    const investmentType = document.querySelector('input[name="investment_type"]:checked')?.value;
    const personalFields = document.getElementById('personal-fields');
    const companyFields = document.getElementById('company-fields');

    // Personal fields
    const personalInputs = ['identity_proof', 'selfie_with_id', 'address_proof', 'wallet_address'];
    // Company fields
    const companyInputs = ['company_name', 'company_registration', 'company_position', 'company_address', 'company_identity_proof', 'company_address_proof', 'legal_existence_doc', 'company_wallet_address'];

    if (investmentType === 'personal') {
        if (personalFields) personalFields.style.display = 'block';
        if (companyFields) companyFields.style.display = 'none';
        // Add required to personal fields only if they don't have existing file
        personalInputs.forEach(id => {
            const el = document.getElementById(id);
            if (el) {
                // Verificar si ya hay un archivo existente
                const container = el.closest('.form-group');
                const hasExistingFile = container && container.querySelector('small.form-text');
                el.required = !hasExistingFile;
            }
        });
        // Remove required from company fields
        companyInputs.forEach(id => {
            const el = document.getElementById(id);
            if (el) el.required = false;
        });
    } else if (investmentType === 'company') {
        if (personalFields) personalFields.style.display = 'none';
        if (companyFields) companyFields.style.display = 'block';
        // Remove required from personal fields
        personalInputs.forEach(id => {
            const el = document.getElementById(id);
            if (el) el.required = false;
        });
        // Add required to company fields only if they don't have existing file
        companyInputs.forEach(id => {
            const el = document.getElementById(id);
            if (el) {
                // Check if there is already an existing file
                const container = el.closest('.form-group');
                const hasExistingFile = container && container.querySelector('small.form-text');
                el.required = !hasExistingFile;
            }
        });
    } else {
        if (personalFields) personalFields.style.display = 'none';
        if (companyFields) companyFields.style.display = 'none';
        // Remove required from all
        personalInputs.concat(companyInputs).forEach(id => {
            const el = document.getElementById(id);
            if (el) el.required = false;
        });
    }
}

// Function to show a wizard step
function showStep(stepId) {
    const steps = document.querySelectorAll('.wizard-step');
    steps.forEach(step => {
        step.classList.add('d-none');
        step.style.display = ''; // reset inline style
    });
    const step = document.getElementById(stepId);
    if (step) {
        step.classList.remove('d-none');
    }
    // Update stepper
    updateStepper(getStepNumber(stepId));
}

// Function to get the step number
function getStepNumber(stepId) {
    const stepMap = {
        'step-personal-data': 1,
        'step-semilla': 2,
        'step-confidentiality': 3,
        'step-investment-type': 4,
        'step-specific-data': 5,
        'step-specific-data-company': 5,
        'step-ubo': 6
    };
    return stepMap[stepId] || 1;
}

// Function to update the stepper
function updateStepper(currentStep) {
    const stepItems = document.querySelectorAll('.step-item');
    const progressFill = document.getElementById('progress-fill');
    const investmentType = document.querySelector('input[name="investment_type"]:checked')?.value;
    const totalSteps = investmentType === 'company' ? 6 : 5;
    const progressPercent = ((currentStep - 1) / (totalSteps - 1)) * 100;

    stepItems.forEach((item, index) => {
        const stepNum = index + 1;
        item.classList.remove('active', 'completed');
        if (stepNum < currentStep) {
            item.classList.add('completed');
        } else if (stepNum === currentStep) {
            item.classList.add('active');
        }
        // Show/hide step 6 based on investment type
        if (stepNum === 6) {
            item.style.display = investmentType === 'company' ? 'block' : 'none';
        }
    });

    if (progressFill) {
        progressFill.style.width = progressPercent + '%';
    }
}

// Function to enable/disable next buttons
function toggleNextButton(step) {
    const checkbox = document.getElementById(`accepted_${step}`);
    const button = document.getElementById(`next-${step}`);
    if (checkbox && button) {
        button.disabled = !checkbox.checked;
    }
}

// Function to validate personal fields
function validatePersonalData() {
    const name = document.getElementById('name').value.trim();
    const email = document.getElementById('email').value.trim();
    const phone = document.getElementById('phone').value.trim();
    const id_type = document.getElementById('id_type').value;
    const id_number = document.getElementById('id_number').value.trim();
    const address = document.getElementById('address').value.trim();
    return name && email && phone && id_type && id_number && address;
}

// Function to enable/disable next-personal-data button
function toggleNextPersonalData() {
    const button = document.getElementById('next-personal-data');
    if (button) {
        button.disabled = !validatePersonalData();
    }
}

// Function to enable/disable next-investment-type button
function toggleNextInvestmentType() {
    const radios = document.querySelectorAll('input[name="investment_type"]');
    const button = document.getElementById('next-investment-type');
    let checked = false;
    radios.forEach(radio => {
        if (radio.checked) checked = true;
    });
    if (button) {
        button.disabled = !checked;
    }
}

// Function to validate company data
function validateCompanyData() {
    const companyName = document.getElementById('company_name')?.value.trim();
    const companyRegistration = document.getElementById('company_registration')?.value.trim();
    const companyPosition = document.getElementById('company_position')?.value.trim();
    const companyAddress = document.getElementById('company_address')?.value.trim();
    const companyWalletAddress = document.getElementById('company_wallet_address')?.value.trim();

    // Check for existing files or new file uploads
    const identityProofInput = document.getElementById('company_identity_proof');
    const identityProofContainer = identityProofInput?.closest('.form-group');
    const hasIdentityProof = (identityProofContainer && identityProofContainer.querySelector('small.form-text')) ||
        (identityProofInput && identityProofInput.files.length > 0);

    const addressProofInput = document.getElementById('company_address_proof');
    const addressProofContainer = addressProofInput?.closest('.form-group');
    const hasAddressProof = (addressProofContainer && addressProofContainer.querySelector('small.form-text')) ||
        (addressProofInput && addressProofInput.files.length > 0);

    const legalDocInput = document.getElementById('legal_existence_doc');
    const legalDocContainer = legalDocInput?.closest('.form-group');
    const hasLegalDoc = (legalDocContainer && legalDocContainer.querySelector('small.form-text')) ||
        (legalDocInput && legalDocInput.files.length > 0);

    return companyName && companyRegistration && companyPosition &&
        companyAddress && companyWalletAddress &&
        hasIdentityProof && hasAddressProof && hasLegalDoc;
}

// Function to enable/disable next-specific-data button (company)
function toggleNextCompanyData() {
    const button = document.getElementById('next-specific-data');
    if (button) {
        button.disabled = !validateCompanyData();
    }
}

// Function to show loading state on button
function showLoading(button, text = 'Guardando...') {
    if (!button) return;
    button.disabled = true;
    const originalText = button.innerHTML;
    button.dataset.originalText = originalText;
    button.innerHTML = `
        <span class="spinner-border spinner-border-sm me-2" role="status" aria-hidden="true"></span>
        ${text}
    `;
    return originalText;
}

// Function to hide loading state on button
function hideLoading(button) {
    if (!button) return;
    button.disabled = false;
    const originalText = button.dataset.originalText;
    if (originalText) {
        button.innerHTML = originalText;
    }
}

// Function to save acceptance via AJAX
async function saveAcceptance(step, accepted) {
    try {
        const response = await fetch(`/my/kyc/save_${step}`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ accepted }),
        });
        const result = await response.json();
        return result.success;
    } catch (error) {
        console.error('Error saving acceptance:', error);
        return false;
    }
}

// Function to save personal data via AJAX
async function savePersonalData() {
    const data = {
        name: document.getElementById('name').value,
        birth_date: document.getElementById('birth_date').value,
        marital_status: document.getElementById('marital_status').value,
        profession: document.getElementById('profession').value,
        phone: document.getElementById('phone').value,
        email: document.getElementById('email').value,
        id_type: document.getElementById('id_type').value,
        id_number: document.getElementById('id_number').value,
        address: document.getElementById('address').value,
    };
    try {
        const response = await fetch('/my/kyc/save_personal_data', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(data),
        });
        const result = await response.json();
        return result.success;
    } catch (error) {
        console.error('Error saving personal data:', error);
        return false;
    }
}

// Function to save investment type via AJAX
async function saveInvestmentType(investmentType) {
    try {
        const response = await fetch('/my/kyc/save_investment_type', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ investment_type: investmentType }),
        });
        const result = await response.json();
        return result.success;
    } catch (error) {
        console.error('Error saving investment type:', error);
        return false;
    }
}

// Function to show specific fields based on investment type
function showSpecificFields(investmentType) {
    const personalFields = document.getElementById('step-specific-data');
    const companyFields = document.getElementById('step-specific-data-company');
    const nextBtn = document.getElementById('next-specific-data');
    const submitBtn = document.getElementById('submit-btn');

    if (investmentType === 'personal') {
        if (personalFields) personalFields.classList.remove('d-none');
        if (companyFields) companyFields.classList.add('d-none');
        if (nextBtn) nextBtn.style.display = 'none';
        if (submitBtn) submitBtn.style.display = 'inline-flex';
    } else if (investmentType === 'company') {
        if (personalFields) personalFields.classList.add('d-none');
        if (companyFields) companyFields.classList.remove('d-none');
        if (nextBtn) nextBtn.style.display = 'inline-flex';
        if (submitBtn) submitBtn.style.display = 'none';
        // Validate and enable/disable button based on current data
        toggleNextCompanyData();
    } else {
        if (personalFields) personalFields.classList.add('d-none');
        if (companyFields) companyFields.classList.add('d-none');
        if (nextBtn) nextBtn.style.display = 'none';
        if (submitBtn) submitBtn.style.display = 'none';
    }
}

// Function to serialize UBOs recursively
function serializeUBOs(container) {
    const entries = [];
    const uboEntries = container.children;
    for (let i = 0; i < uboEntries.length; i++) {
        const entry = uboEntries[i];
        if (!entry.classList.contains('ubo-entry')) continue;

        const type = entry.querySelector('.ubo-type').value;
        const name = entry.querySelector('.ubo-name').value;
        const percentage = entry.querySelector('.ubo-percentage').value;
        
        const uboData = {
            name: name,
            percentage: percentage,
            is_company: type === 'company',
        };

        if (type === 'company') {
            const childrenContainer = entry.querySelector('.children-container');
            uboData.children = serializeUBOs(childrenContainer);
        } else {
            const email = entry.querySelector('.ubo-email').value;
            uboData.email = email;
        }
        
        entries.push(uboData);
    }
    return entries;
}

// Function to initialize UBOs in the specific step
function initializeUBOs() {
    const uboContainer = document.getElementById('ubo-container');
    if (uboContainer && uboContainer.children.length === 0) {
        // Load existing UBOs
        let existingUbos = [];
        try {
            existingUbos = JSON.parse(uboContainer.dataset.ubos || '[]');
        } catch (e) {
            console.error("Error parsing UBOs", e);
        }
        
        // existingUbos.forEach((ubo) => {
        //     const uboEntry = createUBOEntry(ubo, 0);
        //     uboContainer.appendChild(uboEntry);
        // });
        // Correct approach: if using the recursive data structure from view, we iterate.
        // If data-ubos is flat (as it was before my XML edit which included structure), we might need adaptation.
        // My XML edit: `{'name': ..., 'children': [...]}`. So it is recursive.
        
        existingUbos.forEach(ubo => {
             const uboEntry = createUBOEntry(ubo, 0);
             uboContainer.appendChild(uboEntry);
        });
        
        if (existingUbos.length === 0) {
            addUBO();
        }
    }
}

// Function to initialize wizard based on progress
function initializeWizard() {
    // Check progress based on saved data
    const semillaAccepted = document.getElementById('accepted_semilla_commitment').checked;
    const confidentialityAccepted = document.getElementById('accepted_confidentiality').checked;
    const name = document.getElementById('name').value.trim();
    const email = document.getElementById('email').value.trim();
    const phone = document.getElementById('phone').value.trim();
    const idType = document.getElementById('id_type').value;
    const idNumber = document.getElementById('id_number').value.trim();
    const address = document.getElementById('address').value.trim();
    const investmentType = document.querySelector('input[name="investment_type"]:checked')?.value;

    if (!name || !email || !phone || !idType || !idNumber || !address) {
        showStep('step-personal-data');
    } else if (!semillaAccepted) {
        showStep('step-semilla');
    } else if (!confidentialityAccepted) {
        showStep('step-confidentiality');
    } else if (!investmentType) {
        showStep('step-investment-type');
    } else if (investmentType === 'company') {
        // Check if company data is complete
        const companyName = document.getElementById('company_name')?.value.trim();
        const companyRegistration = document.getElementById('company_registration')?.value.trim();
        const companyPosition = document.getElementById('company_position')?.value.trim();
        const companyAddress = document.getElementById('company_address')?.value.trim();
        const companyWalletAddress = document.getElementById('company_wallet_address')?.value.trim();

        // Check for existing files by looking for specific filename indicators
        const identityProofContainer = document.getElementById('company_identity_proof')?.closest('.form-group');
        const hasIdentityProof = identityProofContainer && identityProofContainer.querySelector('small.form-text');

        const addressProofContainer = document.getElementById('company_address_proof')?.closest('.form-group');
        const hasAddressProof = addressProofContainer && addressProofContainer.querySelector('small.form-text');

        const legalDocContainer = document.getElementById('legal_existence_doc')?.closest('.form-group');
        const hasLegalDoc = legalDocContainer && legalDocContainer.querySelector('small.form-text');

        const companyDataComplete = companyName && companyRegistration && companyPosition &&
            companyAddress && companyWalletAddress &&
            hasIdentityProof && hasAddressProof && hasLegalDoc;

        if (companyDataComplete) {
            // Company data is complete, show UBO step
            selectInvestment(investmentType);
            const hidden = document.getElementById('investment_type_hidden');
            if (hidden) hidden.value = investmentType;
            showStep('step-ubo');
            updateStepper(6);
        } else {
            // Company data not complete, show specific data step
            selectInvestment(investmentType);
            const hidden = document.getElementById('investment_type_hidden');
            if (hidden) hidden.value = investmentType;
            const stepId = investmentType === 'company' ? 'step-specific-data-company' : 'step-specific-data';
            showStep(stepId);
            showSpecificFields(investmentType);
        }
    } else {
        // Personal investment - show specific data step
        selectInvestment(investmentType);
        const hidden = document.getElementById('investment_type_hidden');
        if (hidden) hidden.value = investmentType;
        showStep('step-specific-data');
        showSpecificFields(investmentType);
    }
}

// Function to create error div
function createErrorDiv(inputElement) {
    const errorDiv = document.createElement('div');
    errorDiv.className = 'text-danger small mt-1';
    errorDiv.id = inputElement.id + '-error';
    errorDiv.style.display = 'none';
    inputElement.parentNode.appendChild(errorDiv);
    return errorDiv;
}

// Function to validate phone
function validatePhone() {
    const phoneInput = document.getElementById('phone');
    if (!phoneInput) return;
    const phone = phoneInput.value;
    const errorDiv = document.getElementById('phone-error') || createErrorDiv(phoneInput);
    if (phone && (phone.length < 6 || phone.length > 14)) {
        errorDiv.textContent = 'The phone number must have between 6 and 14 digits.';
        errorDiv.style.display = 'block';
        return false;
    } else {
        errorDiv.style.display = 'none';
        return true;
    }
}

// Function to validate email
function validateEmail() {
    const emailInput = document.getElementById('email');
    if (!emailInput) return;
    const email = emailInput.value;
    const errorDiv = document.getElementById('email-error') || createErrorDiv(emailInput);
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    if (email && !emailRegex.test(email)) {
        errorDiv.textContent = 'The email must have a valid format.';
        errorDiv.style.display = 'block';
        return false;
    } else {
        errorDiv.style.display = 'none';
        return true;
    }
}

// Event listeners
document.addEventListener('DOMContentLoaded', function () {
    // Initialize toggle
    toggleInvestmentType();

    // Listener for investment type change
    const investmentRadios = document.querySelectorAll('input[name="investment_type"]');
    investmentRadios.forEach(radio => {
        radio.addEventListener('change', () => {
            toggleInvestmentType();
            toggleNextInvestmentType();
        });
    });

    // Initialize wizard
    initializeWizard();

    // Initialize UBOs when reaching the UBO step
    const uboStep = document.getElementById('step-ubo');
    if (uboStep) {
        // Initialize UBOs immediately if step is already visible
        if (!uboStep.classList.contains('d-none')) {
            initializeUBOs();
        }
        const observer = new MutationObserver(function (mutations) {
            mutations.forEach(function (mutation) {
                if (mutation.type === 'attributes' && mutation.attributeName === 'class') {
                    if (!uboStep.classList.contains('d-none')) {
                        initializeUBOs();
                    }
                }
            });
        });
        observer.observe(uboStep, { attributes: true });
    }

    // Listeners for checkboxes in wizard
    const semillaCheckbox = document.getElementById('accepted_semilla_commitment');
    const confidentialityCheckbox = document.getElementById('accepted_confidentiality');
    if (semillaCheckbox) {
        semillaCheckbox.addEventListener('change', () => toggleNextButton('semilla_commitment'));
    }
    if (confidentialityCheckbox) {
        confidentialityCheckbox.addEventListener('change', () => toggleNextButton('confidentiality'));
    }

    // Listeners for prev buttons
    const prevConfidentiality = document.getElementById('prev-confidentiality');
    if (prevConfidentiality) {
        prevConfidentiality.addEventListener('click', () => {
            showStep('step-semilla');
        });
    }



    const prevInvestmentType = document.getElementById('prev-investment-type');
    if (prevInvestmentType) {
        prevInvestmentType.addEventListener('click', () => {
            showStep('step-confidentiality');
            // toggleNextPersonalData();
        });
    }

    // Handle both prev-specific-data buttons (personal and company)
    const prevSpecificDataButtons = document.querySelectorAll('#prev-specific-data');
    prevSpecificDataButtons.forEach(button => {
        button.addEventListener('click', () => {
            showStep('step-investment-type');
        });
    });

    const prevUbo = document.getElementById('prev-ubo');
    if (prevUbo) {
        prevUbo.addEventListener('click', () => {
            // UBO step is only for company, so go back to company form
            showStep('step-specific-data-company');
        });
    }

    // Listener for UBO form submission
    const kycFormUbo = document.getElementById('kyc-form-ubo');
    if (kycFormUbo) {
        kycFormUbo.addEventListener('submit', function(e) {
            const uboContainer = document.getElementById('ubo-container');
            const ubos = serializeUBOs(uboContainer);
            const ubosJsonInput = document.getElementById('ubos_json');
            ubosJsonInput.value = JSON.stringify(ubos);
            // Allow form submission to proceed
        });
    }

    // Listeners for next buttons
    const nextSemilla = document.getElementById('next-semilla_commitment');
    if (nextSemilla) {
        nextSemilla.addEventListener('click', async () => {
            const accepted = document.getElementById('accepted_semilla_commitment').checked;
            if (accepted) {
                showLoading(nextSemilla, 'Guardando aceptación...');
                const success = await saveAcceptance('semilla', accepted);
                hideLoading(nextSemilla);
                if (success) {
                    showStep('step-confidentiality');
                }
            }
        });
    }


    // Listeners for previus buttons
    const prevSemilla = document.getElementById('prev-semilla_commitment');
    if (prevSemilla) {
        prevSemilla.addEventListener('click', async () => {
            showStep('step-personal-data');
            toggleNextPersonalData();
        });
    }

    const nextConfidentiality = document.getElementById('next-confidentiality');
    if (nextConfidentiality) {
        nextConfidentiality.addEventListener('click', async () => {
            const accepted = document.getElementById('accepted_confidentiality').checked;
            if (accepted) {
                showLoading(nextConfidentiality, 'Guardando aceptación...');
                const success = await saveAcceptance('confidentiality', accepted);
                hideLoading(nextConfidentiality);
                if (success) {
                    showStep('step-investment-type');
                }
            }
        });
    }

    // Listeners for new steps
    const nextPersonalData = document.getElementById('next-personal-data');
    if (nextPersonalData) {
        nextPersonalData.addEventListener('click', async () => {
            showLoading(nextPersonalData, 'Guardando datos personales...');
            const success = await savePersonalData();
            hideLoading(nextPersonalData);
            if (success) {
                showStep('step-semilla');
            }
        });
    }

    const nextInvestmentType = document.getElementById('next-investment-type');
    if (nextInvestmentType) {
        nextInvestmentType.addEventListener('click', async () => {
            const investmentType = document.querySelector('input[name="investment_type"]:checked')?.value;
            if (investmentType) {
                showLoading(nextInvestmentType, 'Guardando tipo de inversión...');
                const success = await saveInvestmentType(investmentType);
                hideLoading(nextInvestmentType);
                if (success) {
                    showSpecificFields(investmentType);
                    // Show the correct step based on investment type
                    const stepId = investmentType === 'company' ? 'step-specific-data-company' : 'step-specific-data';
                    showStep(stepId);
                    updateStepper(5); // Update stepper to show step 6 if company
                    // Update hidden input for form submission
                    const hidden = document.getElementById('investment_type_hidden');
                    if (hidden) hidden.value = investmentType;
                }
            }
        });
    }

    const nextSpecificData = document.getElementById('next-specific-data');
    if (nextSpecificData) {
        nextSpecificData.addEventListener('click', async () => {
            // Save company data before proceeding to UBO step
            const investmentType = document.querySelector('input[name="investment_type"]:checked')?.value;
            if (investmentType === 'company') {
                showLoading(nextSpecificData, 'Guardando datos de empresa...');
                // Use FormData to handle files
                const formData = new FormData();

                // Add text fields
                formData.append('company_name', document.getElementById('company_name')?.value || '');
                formData.append('company_registration', document.getElementById('company_registration')?.value || '');
                formData.append('company_position', document.getElementById('company_position')?.value || '');
                formData.append('company_website', document.getElementById('company_website')?.value || '');
                formData.append('company_address', document.getElementById('company_address')?.value || '');
                formData.append('company_wallet_address', document.getElementById('company_wallet_address')?.value || '');
                formData.append('company_comments', document.getElementById('company_comments')?.value || '');

                // Add file fields
                const companyIdentityProof = document.getElementById('company_identity_proof');
                if (companyIdentityProof && companyIdentityProof.files.length > 0) {
                    formData.append('company_identity_proof', companyIdentityProof.files[0]);
                }

                const companyAddressProof = document.getElementById('company_address_proof');
                if (companyAddressProof && companyAddressProof.files.length > 0) {
                    formData.append('company_address_proof', companyAddressProof.files[0]);
                }

                const legalExistenceDoc = document.getElementById('legal_existence_doc');
                if (legalExistenceDoc && legalExistenceDoc.files.length > 0) {
                    formData.append('legal_existence_doc', legalExistenceDoc.files[0]);
                }

                try {
                    const response = await fetch('/my/kyc/save_company_data', {
                        method: 'POST',
                        body: formData,
                    });
                    const result = await response.json();
                    hideLoading(nextSpecificData);
                    if (result.success) {
                        showStep('step-ubo');
                        updateStepper(6);
                    } else {
                        alert('Error saving company data.');
                    }
                } catch (error) {
                    console.error('Error saving company data:', error);
                    hideLoading(nextSpecificData);
                    alert('Error saving company data.');
                }
            } else {
                // For personal investment, this button shouldn't be visible, but just in case
                console.warn('Continue button clicked for personal investment type');
            }
        });
    }

    // Listeners for real-time validation
    const phoneInput = document.getElementById('phone');
    if (phoneInput) {
        phoneInput.addEventListener('input', validatePhone);
        phoneInput.addEventListener('blur', validatePhone);
    }

    const emailInput = document.getElementById('email');
    if (emailInput) {
        emailInput.addEventListener('input', () => {
            validateEmail();
            toggleNextPersonalData();
        });
        emailInput.addEventListener('blur', validateEmail);
    }

    const nameInput = document.getElementById('name');
    if (nameInput) {
        nameInput.addEventListener('input', toggleNextPersonalData);
    }

    const birthDateInput = document.getElementById('birth_date');
    if (birthDateInput) {
        birthDateInput.addEventListener('input', toggleNextPersonalData);
    }

    const maritalStatusInput = document.getElementById('marital_status');
    if (maritalStatusInput) {
        maritalStatusInput.addEventListener('change', toggleNextPersonalData);
    }

    const professionInput = document.getElementById('profession');
    if (professionInput) {
        professionInput.addEventListener('input', toggleNextPersonalData);
    }

    const phoneInput2 = document.getElementById('phone');
    if (phoneInput2) {
        phoneInput2.addEventListener('input', () => {
            validatePhone();
            toggleNextPersonalData();
        });
    }

    const idTypeInput = document.getElementById('id_type');
    if (idTypeInput) {
        idTypeInput.addEventListener('change', toggleNextPersonalData);
    }

    const idNumberInput = document.getElementById('id_number');
    if (idNumberInput) {
        idNumberInput.addEventListener('input', toggleNextPersonalData);
    }

    const addressInput = document.getElementById('address');
    if (addressInput) {
        addressInput.addEventListener('input', toggleNextPersonalData);
    }

    // Event listeners for company fields
    const companyNameInput = document.getElementById('company_name');
    if (companyNameInput) {
        companyNameInput.addEventListener('input', toggleNextCompanyData);
    }

    const companyRegistrationInput = document.getElementById('company_registration');
    if (companyRegistrationInput) {
        companyRegistrationInput.addEventListener('input', toggleNextCompanyData);
    }

    const companyPositionInput = document.getElementById('company_position');
    if (companyPositionInput) {
        companyPositionInput.addEventListener('input', toggleNextCompanyData);
    }

    const companyAddressInput = document.getElementById('company_address');
    if (companyAddressInput) {
        companyAddressInput.addEventListener('input', toggleNextCompanyData);
    }

    const companyWalletAddressInput = document.getElementById('company_wallet_address');
    if (companyWalletAddressInput) {
        companyWalletAddressInput.addEventListener('input', toggleNextCompanyData);
    }

    const companyIdentityProofInput = document.getElementById('company_identity_proof');
    if (companyIdentityProofInput) {
        companyIdentityProofInput.addEventListener('change', toggleNextCompanyData);
    }

    const companyAddressProofInput = document.getElementById('company_address_proof');
    if (companyAddressProofInput) {
        companyAddressProofInput.addEventListener('change', toggleNextCompanyData);
    }

    const legalExistenceDocInput = document.getElementById('legal_existence_doc');
    if (legalExistenceDocInput) {
        legalExistenceDocInput.addEventListener('change', toggleNextCompanyData);
    }

    // Initialize next buttons
    toggleNextButton('semilla_commitment');
    toggleNextButton('confidentiality');
    toggleNextPersonalData();
    toggleNextInvestmentType();
    toggleNextCompanyData();

    // Validate initial fields
    validatePhone();
    validateEmail();

    // Event listeners for UBO
    const addUboBtn = document.getElementById('add-ubo');
    if (addUboBtn) {
        addUboBtn.addEventListener('click', addUBO);
    }

    // Event delegation for remove UBO
    document.addEventListener('click', function (e) {
        if (e.target.classList.contains('remove-ubo')) {
            const index = parseInt(e.target.getAttribute('data-index'));
            removeUBO(index);
        }
    });

    // File validation on submit
    const form = document.getElementById('kyc-form');
    if (form) {
        form.addEventListener('submit', function (e) {
            // Validar teléfono y email
            const phoneValid = validatePhone();
            const emailValid = validateEmail();
            if (!phoneValid || !emailValid) {
                e.preventDefault();
                return false;
            }

            const investmentType = document.getElementById('investment_type_hidden').value;
            if (investmentType === 'personal') {
                const identityProof = document.getElementById('identity_proof');
                const selfieWithId = document.getElementById('selfie_with_id');
                const addressProof = document.getElementById('address_proof');
                if (identityProof && identityProof.required && identityProof.files.length === 0) {
                    alert('You must select the proof of identity.');
                    e.preventDefault();
                    return false;
                }
                if (selfieWithId && selfieWithId.required && selfieWithId.files.length === 0) {
                    alert('You must select the selfie with ID.');
                    e.preventDefault();
                    return false;
                }
                if (addressProof && addressProof.required && addressProof.files.length === 0) {
                    alert('You must select the proof of address.');
                    e.preventDefault();
                    return false;
                }
            } else if (investmentType === 'company') {
                const companyIdentityProof = document.getElementById('company_identity_proof');
                const companyAddressProof = document.getElementById('company_address_proof');
                const legalExistenceDoc = document.getElementById('legal_existence_doc');
                if (companyIdentityProof && companyIdentityProof.required && companyIdentityProof.files.length === 0) {
                    alert('You must select the company proof of identity.');
                    e.preventDefault();
                    return false;
                }
                if (companyAddressProof && companyAddressProof.required && companyAddressProof.files.length === 0) {
                    alert('You must select the company proof of address.');
                    e.preventDefault();
                    return false;
                }
                if (legalExistenceDoc && legalExistenceDoc.required && legalExistenceDoc.files.length === 0) {
                    alert('You must select the legal existence document.');
                    e.preventDefault();
                    return false;
                }
                // UBO validation is now handled in step 6, not here
            }
        });
    }

    // UBO form validation
    const uboForm = document.getElementById('kyc-form-ubo');
    if (uboForm) {
        uboForm.addEventListener('submit', function (e) {
            const uboEntries = document.querySelectorAll('.ubo-entry');
            if (uboEntries.length === 0) {
                alert('You must add at least one Ultimate Beneficial Owner (UBO).');
                e.preventDefault();
                return false;
            }
            let hasValidUbo = false;
            uboEntries.forEach(entry => {
                const name = entry.querySelector('input[name^="ubo_name_"]').value.trim();
                const email = entry.querySelector('input[name^="ubo_email_"]').value.trim();
                const percentage = entry.querySelector('input[name^="ubo_percentage_"]').value;
                if (name && email && percentage) {
                    hasValidUbo = true;
                }
            });
            if (!hasValidUbo) {
                alert('You must complete at least one Ultimate Beneficial Owner (UBO) with name, email and percentage.');
                e.preventDefault();
                return false;
            }
        });
    }
});
