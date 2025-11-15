// Global function for investment selection
window.selectInvestment = function(value) {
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

// Function to create UBO entry
function createUBOEntry(index) {
    const uboDiv = document.createElement('div');
    uboDiv.className = 'ubo-entry mb-4 border p-3 rounded';
    uboDiv.setAttribute('data-index', index);
    uboDiv.innerHTML = `
        <div class="d-flex justify-content-between align-items-center mb-3">
            <h6 class="mb-0">UBO ${index + 1}</h6>
            <button type="button" class="btn btn-sm btn-danger remove-ubo" data-index="${index}">Remove</button>
        </div>
        <div class="mb-3">
            <label for="ubo_name_${index}" class="form-label">UBO Name *</label>
            <input type="text" class="form-control" name="ubo_name_${index}" id="ubo_name_${index}" required="required"/>
        </div>
        <div class="mb-3">
            <label for="ubo_email_${index}" class="form-label">UBO Email *</label>
            <input type="email" class="form-control" name="ubo_email_${index}" id="ubo_email_${index}" required="required"/>
        </div>
        <div class="mb-3">
            <label for="ubo_percentage_${index}" class="form-label">Ownership Percentage *</label>
            <input type="number" class="form-control" name="ubo_percentage_${index}" id="ubo_percentage_${index}" min="0" max="100" required="required"/>
        </div>
    `;
    return uboDiv;
}

// Function to add UBO
function addUBO() {
    const container = document.getElementById('ubo-container');
    if (!container) return;
    const currentCount = container.children.length;
    const uboEntry = createUBOEntry(currentCount);
    container.appendChild(uboEntry);
}

// Function to remove UBO
function removeUBO(index) {
    const uboEntry = document.querySelector(`.ubo-entry[data-index="${index}"]`);
    if (uboEntry) {
        uboEntry.remove();
        // Reindex the remaining
        const entries = document.querySelectorAll('.ubo-entry');
        entries.forEach((entry, i) => {
            entry.setAttribute('data-index', i);
            entry.querySelector('h6').textContent = `UBO ${i + 1}`;
            entry.querySelector('.remove-ubo').setAttribute('data-index', i);
            // Update IDs and names
            const inputs = entry.querySelectorAll('input');
            inputs.forEach(input => {
                const name = input.name.replace(/\d+$/, i);
                const id = input.id.replace(/\d+$/, i);
                input.name = name;
                input.id = id;
                const label = entry.querySelector(`label[for="${input.id.replace(i, i-1)}"]`);
                if (label) label.setAttribute('for', id);
            });
        });
    }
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
        'step-semilla': 1,
        'step-confidentiality': 2,
        'step-personal-data': 3,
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

// Function to initialize UBOs in the specific step
function initializeUBOs() {
    const uboContainer = document.getElementById('ubo-container');
    if (uboContainer && uboContainer.children.length === 0) {
        // Only initialize if there are no UBOs already created
        // Load existing UBOs
        const existingUbos = JSON.parse(uboContainer.dataset.ubos || '[]');
        console.log('Existing UBOs:', existingUbos); // Debug log
        existingUbos.forEach((ubo, index) => {
            const uboEntry = createUBOEntry(index);
            uboContainer.appendChild(uboEntry);
            // Fill the fields
            document.getElementById(`ubo_name_${index}`).value = ubo.name || '';
            document.getElementById(`ubo_email_${index}`).value = ubo.email || '';
            document.getElementById(`ubo_percentage_${index}`).value = ubo.percentage || '';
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

    if (!semillaAccepted) {
        showStep('step-semilla');
    } else if (!confidentialityAccepted) {
        showStep('step-confidentiality');
    } else if (!name || !email || !phone || !idType || !idNumber || !address) {
        showStep('step-personal-data');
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
document.addEventListener('DOMContentLoaded', function() {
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
        const observer = new MutationObserver(function(mutations) {
            mutations.forEach(function(mutation) {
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

    const prevPersonalData = document.getElementById('prev-personal-data');
    if (prevPersonalData) {
        prevPersonalData.addEventListener('click', () => {
            showStep('step-confidentiality');
        });
    }

    const prevInvestmentType = document.getElementById('prev-investment-type');
    if (prevInvestmentType) {
        prevInvestmentType.addEventListener('click', () => {
            showStep('step-personal-data');
            toggleNextPersonalData();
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

    const nextConfidentiality = document.getElementById('next-confidentiality');
    if (nextConfidentiality) {
        nextConfidentiality.addEventListener('click', async () => {
            const accepted = document.getElementById('accepted_confidentiality').checked;
            if (accepted) {
                showLoading(nextConfidentiality, 'Guardando aceptación...');
                const success = await saveAcceptance('confidentiality', accepted);
                hideLoading(nextConfidentiality);
                if (success) {
                    showStep('step-personal-data');
                    toggleNextPersonalData();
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
                showStep('step-investment-type');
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
    document.addEventListener('click', function(e) {
        if (e.target.classList.contains('remove-ubo')) {
            const index = parseInt(e.target.getAttribute('data-index'));
            removeUBO(index);
        }
    });

    // File validation on submit
    const form = document.getElementById('kyc-form');
    if (form) {
        form.addEventListener('submit', function(e) {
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
        uboForm.addEventListener('submit', function(e) {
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
