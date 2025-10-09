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

// Función para crear entrada UBO
function createUBOEntry(index) {
    const uboDiv = document.createElement('div');
    uboDiv.className = 'ubo-entry mb-4 border p-3 rounded';
    uboDiv.setAttribute('data-index', index);
    uboDiv.innerHTML = `
        <div class="d-flex justify-content-between align-items-center mb-3">
            <h6 class="mb-0">UBO ${index + 1}</h6>
            <button type="button" class="btn btn-sm btn-danger remove-ubo" data-index="${index}">Eliminar</button>
        </div>
        <div class="mb-3">
            <label for="ubo_name_${index}" class="form-label">Nombre del UBO *</label>
            <input type="text" class="form-control" name="ubo_name_${index}" id="ubo_name_${index}" required="required"/>
        </div>
        <div class="mb-3">
            <label for="ubo_email_${index}" class="form-label">Correo Electrónico del UBO *</label>
            <input type="email" class="form-control" name="ubo_email_${index}" id="ubo_email_${index}" required="required"/>
        </div>
        <div class="mb-3">
            <label for="ubo_percentage_${index}" class="form-label">Porcentaje de Propiedad *</label>
            <input type="number" class="form-control" name="ubo_percentage_${index}" id="ubo_percentage_${index}" min="0" max="100" required="required"/>
        </div>
    `;
    return uboDiv;
}

// Función para agregar UBO
function addUBO() {
    const container = document.getElementById('ubo-container');
    if (!container) return;
    const currentCount = container.children.length;
    const uboEntry = createUBOEntry(currentCount);
    container.appendChild(uboEntry);
}

// Función para remover UBO
function removeUBO(index) {
    const uboEntry = document.querySelector(`.ubo-entry[data-index="${index}"]`);
    if (uboEntry) {
        uboEntry.remove();
        // Reindexar los restantes
        const entries = document.querySelectorAll('.ubo-entry');
        entries.forEach((entry, i) => {
            entry.setAttribute('data-index', i);
            entry.querySelector('h6').textContent = `UBO ${i + 1}`;
            entry.querySelector('.remove-ubo').setAttribute('data-index', i);
            // Actualizar IDs y names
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

// Función para alternar campos basados en tipo de inversión
function toggleInvestmentType() {
    const investmentType = document.querySelector('input[name="investment_type"]:checked')?.value;
    const personalFields = document.getElementById('personal-fields');
    const companyFields = document.getElementById('company-fields');

    // Campos personales
    const personalInputs = ['identity_proof', 'selfie_with_id', 'address_proof', 'wallet_address'];
    // Campos empresariales
    const companyInputs = ['company_name', 'company_registration', 'company_position', 'company_address', 'company_identity_proof', 'company_address_proof', 'legal_existence_doc', 'company_wallet_address'];

    if (investmentType === 'personal') {
        if (personalFields) personalFields.style.display = 'block';
        if (companyFields) companyFields.style.display = 'none';
        // Agregar required a campos personales solo si no tienen archivo existente
        personalInputs.forEach(id => {
            const el = document.getElementById(id);
            if (el) {
                // Verificar si ya hay un archivo existente
                const container = el.closest('.form-group');
                const hasExistingFile = container && container.querySelector('small.form-text');
                el.required = !hasExistingFile;
            }
        });
        // Quitar required de campos empresariales
        companyInputs.forEach(id => {
            const el = document.getElementById(id);
            if (el) el.required = false;
        });
    } else if (investmentType === 'company') {
        if (personalFields) personalFields.style.display = 'none';
        if (companyFields) companyFields.style.display = 'block';
        // Quitar required de campos personales
        personalInputs.forEach(id => {
            const el = document.getElementById(id);
            if (el) el.required = false;
        });
        // Agregar required a campos empresariales solo si no tienen archivo existente
        companyInputs.forEach(id => {
            const el = document.getElementById(id);
            if (el) {
                // Verificar si ya hay un archivo existente
                const container = el.closest('.form-group');
                const hasExistingFile = container && container.querySelector('small.form-text');
                el.required = !hasExistingFile;
            }
        });
    } else {
        if (personalFields) personalFields.style.display = 'none';
        if (companyFields) companyFields.style.display = 'none';
        // Quitar required de todos
        personalInputs.concat(companyInputs).forEach(id => {
            const el = document.getElementById(id);
            if (el) el.required = false;
        });
    }
}

// Función para mostrar un paso del wizard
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
    // Actualizar stepper
    updateStepper(getStepNumber(stepId));
}

// Función para obtener el número del paso
function getStepNumber(stepId) {
    const stepMap = {
        'step-semilla': 1,
        'step-confidentiality': 2,
        'step-personal-data': 3,
        'step-investment-type': 4,
        'step-specific-data': 5
    };
    return stepMap[stepId] || 1;
}

// Función para actualizar el stepper
function updateStepper(currentStep) {
    const stepItems = document.querySelectorAll('.step-item');
    const progressFill = document.getElementById('progress-fill');
    const totalSteps = 5;
    const progressPercent = ((currentStep - 1) / (totalSteps - 1)) * 100;

    stepItems.forEach((item, index) => {
        const stepNum = index + 1;
        item.classList.remove('active', 'completed');
        if (stepNum < currentStep) {
            item.classList.add('completed');
        } else if (stepNum === currentStep) {
            item.classList.add('active');
        }
    });

    if (progressFill) {
        progressFill.style.width = progressPercent + '%';
    }
}

// Función para habilitar/deshabilitar botones next
function toggleNextButton(step) {
    const checkbox = document.getElementById(`accepted_${step}`);
    const button = document.getElementById(`next-${step}`);
    if (checkbox && button) {
        button.disabled = !checkbox.checked;
    }
}

// Función para validar campos personales
function validatePersonalData() {
    const name = document.getElementById('name').value.trim();
    const email = document.getElementById('email').value.trim();
    const phone = document.getElementById('phone').value.trim();
    const id_type = document.getElementById('id_type').value;
    const id_number = document.getElementById('id_number').value.trim();
    const address = document.getElementById('address').value.trim();
    return name && email && phone && id_type && id_number && address;
}

// Función para habilitar/deshabilitar botón next-personal-data
function toggleNextPersonalData() {
    const button = document.getElementById('next-personal-data');
    if (button) {
        button.disabled = !validatePersonalData();
    }
}

// Función para habilitar/deshabilitar botón next-investment-type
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

// Función para guardar aceptación vía AJAX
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

// Función para guardar datos personales vía AJAX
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

// Función para guardar tipo de inversión vía AJAX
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

// Función para mostrar campos específicos basados en tipo de inversión
function showSpecificFields(investmentType) {
    const personalFields = document.getElementById('personal-fields');
    const companyFields = document.getElementById('company-fields');
    if (investmentType === 'personal') {
        if (personalFields) personalFields.style.display = 'block';
        if (companyFields) companyFields.style.display = 'none';
    } else if (investmentType === 'company') {
        if (personalFields) personalFields.style.display = 'none';
        if (companyFields) companyFields.style.display = 'block';
        // Inicializar UBOs
        const uboContainer = document.getElementById('ubo-container');
        if (uboContainer) {
            // Cargar UBOs existentes
            const existingUbos = JSON.parse(uboContainer.dataset.ubos || '[]');
            existingUbos.forEach(ubo => {
                const index = uboContainer.children.length;
                const uboEntry = createUBOEntry(index);
                uboContainer.appendChild(uboEntry);
                // Llenar los campos
                document.getElementById(`ubo_name_${index}`).value = ubo.name || '';
                document.getElementById(`ubo_email_${index}`).value = ubo.email || '';
                document.getElementById(`ubo_percentage_${index}`).value = ubo.percentage || '';
            });
            if (existingUbos.length === 0) {
                addUBO();
            }
        }
    } else {
        if (personalFields) personalFields.style.display = 'none';
        if (companyFields) companyFields.style.display = 'none';
    }
}

// Función para inicializar wizard basado en progreso
function initializeWizard() {
    // Verificar el progreso basado en los datos guardados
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
    } else {
        // Reflejar la selección inicial en la UI
        selectInvestment(investmentType);
        const hidden = document.getElementById('investment_type_hidden');
        if (hidden) hidden.value = investmentType;
        showStep('step-specific-data');
        showSpecificFields(investmentType);
    }
}

// Función para crear div de error
function createErrorDiv(inputElement) {
    const errorDiv = document.createElement('div');
    errorDiv.className = 'text-danger small mt-1';
    errorDiv.id = inputElement.id + '-error';
    errorDiv.style.display = 'none';
    inputElement.parentNode.appendChild(errorDiv);
    return errorDiv;
}

// Función para validar teléfono
function validatePhone() {
    const phoneInput = document.getElementById('phone');
    if (!phoneInput) return;
    const phone = phoneInput.value;
    const errorDiv = document.getElementById('phone-error') || createErrorDiv(phoneInput);
    if (phone && (phone.length < 6 || phone.length > 14)) {
        errorDiv.textContent = 'El número de teléfono debe tener entre 6 y 14 dígitos.';
        errorDiv.style.display = 'block';
        return false;
    } else {
        errorDiv.style.display = 'none';
        return true;
    }
}

// Función para validar email
function validateEmail() {
    const emailInput = document.getElementById('email');
    if (!emailInput) return;
    const email = emailInput.value;
    const errorDiv = document.getElementById('email-error') || createErrorDiv(emailInput);
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    if (email && !emailRegex.test(email)) {
        errorDiv.textContent = 'El correo electrónico debe tener un formato válido.';
        errorDiv.style.display = 'block';
        return false;
    } else {
        errorDiv.style.display = 'none';
        return true;
    }
}

// Event listeners
document.addEventListener('DOMContentLoaded', function() {
    // Inicializar toggle
    toggleInvestmentType();

    // Listener para cambio de tipo de inversión
    const investmentRadios = document.querySelectorAll('input[name="investment_type"]');
    investmentRadios.forEach(radio => {
        radio.addEventListener('change', () => {
            toggleInvestmentType();
            toggleNextInvestmentType();
        });
    });

    // Inicializar wizard
    initializeWizard();

    // Listeners para checkboxes en wizard
    const semillaCheckbox = document.getElementById('accepted_semilla_commitment');
    const confidentialityCheckbox = document.getElementById('accepted_confidentiality');
    if (semillaCheckbox) {
        semillaCheckbox.addEventListener('change', () => toggleNextButton('semilla_commitment'));
    }
    if (confidentialityCheckbox) {
        confidentialityCheckbox.addEventListener('change', () => toggleNextButton('confidentiality'));
    }

    // Listeners para botones prev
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

    const prevSpecificData = document.getElementById('prev-specific-data');
    if (prevSpecificData) {
        prevSpecificData.addEventListener('click', () => {
            showStep('step-investment-type');
        });
    }

    // Listeners para botones next
    const nextSemilla = document.getElementById('next-semilla_commitment');
    if (nextSemilla) {
        nextSemilla.addEventListener('click', async () => {
            const accepted = document.getElementById('accepted_semilla_commitment').checked;
            if (accepted) {
                const success = await saveAcceptance('semilla', accepted);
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
                const success = await saveAcceptance('confidentiality', accepted);
                if (success) {
                    showStep('step-personal-data');
                    toggleNextPersonalData();
                }
            }
        });
    }

    // Listeners para nuevos pasos
    const nextPersonalData = document.getElementById('next-personal-data');
    if (nextPersonalData) {
        nextPersonalData.addEventListener('click', async () => {
            const success = await savePersonalData();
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
                const success = await saveInvestmentType(investmentType);
                if (success) {
                    showSpecificFields(investmentType);
                    showStep('step-specific-data');
                }
            }
        });
    }

    // Listeners para validación en tiempo real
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

    // Inicializar botones next
    toggleNextButton('semilla_commitment');
    toggleNextButton('confidentiality');
    toggleNextPersonalData();
    toggleNextInvestmentType();

    // Validar campos iniciales
    validatePhone();
    validateEmail();

    // Event listeners para UBO
    const addUboBtn = document.getElementById('add-ubo');
    if (addUboBtn) {
        addUboBtn.addEventListener('click', addUBO);
    }

    // Event delegation para remove UBO
    document.addEventListener('click', function(e) {
        if (e.target.classList.contains('remove-ubo')) {
            const index = parseInt(e.target.getAttribute('data-index'));
            removeUBO(index);
        }
    });

    // Validación de archivos en submit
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

            const investmentType = document.getElementById('investment_type').value;
            if (investmentType === 'personal') {
                const identityProof = document.getElementById('identity_proof');
                const selfieWithId = document.getElementById('selfie_with_id');
                const addressProof = document.getElementById('address_proof');
                if (identityProof && identityProof.required && identityProof.files.length === 0) {
                    alert('Debe seleccionar el comprobante de identidad.');
                    e.preventDefault();
                    return false;
                }
                if (selfieWithId && selfieWithId.required && selfieWithId.files.length === 0) {
                    alert('Debe seleccionar el selfie con documento.');
                    e.preventDefault();
                    return false;
                }
                if (addressProof && addressProof.required && addressProof.files.length === 0) {
                    alert('Debe seleccionar el comprobante de domicilio.');
                    e.preventDefault();
                    return false;
                }
            } else if (investmentType === 'company') {
                const companyIdentityProof = document.getElementById('company_identity_proof');
                const companyAddressProof = document.getElementById('company_address_proof');
                const legalExistenceDoc = document.getElementById('legal_existence_doc');
                if (companyIdentityProof && companyIdentityProof.required && companyIdentityProof.files.length === 0) {
                    alert('Debe seleccionar el comprobante de identidad de la empresa.');
                    e.preventDefault();
                    return false;
                }
                if (companyAddressProof && companyAddressProof.required && companyAddressProof.files.length === 0) {
                    alert('Debe seleccionar el comprobante de domicilio de la empresa.');
                    e.preventDefault();
                    return false;
                }
                if (legalExistenceDoc && legalExistenceDoc.required && legalExistenceDoc.files.length === 0) {
                    alert('Debe seleccionar el documento de existencia legal.');
                    e.preventDefault();
                    return false;
                }
            }
        });
    }
});