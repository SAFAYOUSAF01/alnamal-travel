// static/admin/js/manual_invoice_calc.js
(function($) {
    $(document).ready(function() {
        const calcMap = {
            'Flight': {
                customer: ['equivalent_base_fare', 'tax_amount'],
                supplier: ['equivalent_base_fare']
            },
            'Visa': { customer: ['visa_receivable'], supplier: ['visa_payable'] },
            'Insurance': { customer: ['insurance_receivable', 'insurance_advance_tax'], supplier: ['insurance_payable'] },
            'Hotel': { customer: ['pkr_rec'], supplier: ['pkr_pay'] },
            'Transfer': { customer: ['transfer_pkr_rec'], supplier: ['transfer_pkr_pay'] },
            'Activity': { customer: ['activity_pkr_rec'], supplier: ['activity_pkr_pay'] },
            'General Invoice': { customer: ['general_receivable'], supplier: ['general_payable'] }
        };

        const toNum = v => parseFloat(v) || 0;

        // Format: 1,234.56
        const formatPKR = num => {
            return num.toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
        };

        window.recalcTotals = function() {
            const svc = $('#id_service_type').val();
            const map = calcMap[svc] || { customer: [], supplier: [] };
            const cust = map.customer.reduce((s, f) => s + toNum($('#id_' + f).val()), 0);
            const supp = map.supplier.reduce((s, f) => s + toNum($('#id_' + f).val()), 0);

            $('#calc-customer').text(`PKR ${formatPKR(cust)}`);
            $('#calc-supplier').text(`PKR ${formatPKR(supp)}`);
            $('#id_total_customer_pkr').val(cust.toFixed(2));
            $('#id_total_supplier_pkr').val(supp.toFixed(2));
        };

        $(document).on('input change', '[id^="id_"]', window.recalcTotals);
        setTimeout(window.recalcTotals, 200);
    });
})(django.jQuery);