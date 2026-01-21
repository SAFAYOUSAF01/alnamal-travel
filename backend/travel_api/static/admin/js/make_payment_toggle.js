document.addEventListener('DOMContentLoaded', function() {
    const paymentType = document.getElementById('id_payment_type');
    const supplierField = document.querySelector('.field-supplier');
    const companyField = document.querySelector('.field-company');

    function toggleFields() {
        if (!paymentType) return;

        if (paymentType.value === 'supplier') {
            supplierField.style.display = '';
            companyField.style.display = 'none';
        } else if (paymentType.value === 'customer') {
            supplierField.style.display = 'none';
            companyField.style.display = '';
        } else {
            supplierField.style.display = 'none';
            companyField.style.display = 'none';
        }
    }

    if (paymentType) {
        paymentType.addEventListener('change', toggleFields);
        toggleFields(); // Run on load
    }
});

