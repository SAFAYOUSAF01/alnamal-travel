// static/admin/js/manual_invoice.js
(function($) {
    $(document).ready(function() {

        // All possible fields (for hiding)
        var allFields = [
            // Flight
            'pax_type', 'title', 'first_name', 'last_name', 'passport_no', 'ticket_no',
            'ticket_class', 'airline_code', 'flight_number', 'origin', 'destination',
            'flight_date', 'seat_or_baggage_info', 'equivalent_base_fare', 'tax_name', 'tax_amount',

            // Insurance
            'insurance_destination', 'insurance_country', 'insurance_duration',
            'insurance_plan_type', 'insurance_travel_date', 'insurance_payable', 
            'insurance_receivable', 'insurance_advance_tax', 'insurance_pax_type', 
            'insurance_title', 'insurance_first_name', 'insurance_f_name', 'insurance_last_name',

            // Hotel
            'total_rooms', 'hotel_pax_type', 'hotel_title', 'hotel_first_name', 'hotel_last_name',
            'hotel_name', 'room_type', 'board_type', 'nationality', 'check_in', 'check_out',
            'curr_type', 'curr_pay', 'curr_rec', 'pkr_pay', 'pkr_rec', 'total', 'type_of_currency',

            // Transfer
            'transfer_pax_type', 'transfer_title', 'transfer_first_name', 'transfer_f_name', 'transfer_last_name',
            'pickup_location', 'dropoff_location', 'pickup_date', 'dropoff_date', 
            'transfer_curr_type', 'transfer_curr_pay', 'transfer_curr_rec', 'transfer_pkr_pay', 'transfer_pkr_rec',

            // Activity
            'activity_pax_type', 'activity_title', 'activity_first_name', 'activity_f_name', 'activity_last_name',
            'activity_curr_type', 'activity_curr_pay', 'activity_curr_rec', 'activity_pkr_pay', 'activity_pkr_rec',
            'activity_destination_city', 'activity_tour_name', 'activity_date', 

            // Umrah
            'umrah_country',

            // General
            'general_pax_type', 'general_title', 'general_first_name', 'general_f_name', 'general_last_name',
            'date_of_birth', 'general_passport_no', 'general_receivable', 'general_payable', 'general_description',

            // Visa
            'visa_country', 'visa_description', 'visa_passenger_type', 
            'visa_payable', 'visa_receivable', 'visa_complete_name', 'visa_nationality', 'visa_passport_no'
        ];

        // Hide all field rows initially (except PNR — it's in General Info)
        allFields.forEach(function(field) {
            $('#id_' + field).closest('.form-row').hide();
        });

        // Hide all service sections
        $('.pax-section, .segment-section, .fare-section, ' +
          '.visa-section, .insurance-section, .hotel-section, ' +
          '.transfer-section, .activity-section, .general-section, .umrah-section').hide();

        function toggleFields() {
            var serviceType = $('#id_service_type').val();

            // === HIDE EVERYTHING ===
            allFields.forEach(function(field) {
                $('#id_' + field).closest('.form-row').hide();
            });
            $('.pax-section, .segment-section, .fare-section, ' +
              '.visa-section, .insurance-section, .hotel-section, ' +
              '.transfer-section, .activity-section, .general-section, .umrah-section').hide();

            // === FIELD GROUPS PER SERVICE ===
            var fieldGroups = {
                'Flight': [
                    // PAX
                    'pax_type', 'title', 'first_name', 'last_name', 'passport_no', 'ticket_no',
                    // SEGMENT
                    'ticket_class', 'airline_code', 'flight_number', 'origin', 'destination',
                    'flight_date', 'seat_or_baggage_info',
                    // FARE
                    'equivalent_base_fare', 'tax_name', 'tax_amount'
                    // PNR is in General Info — always visible for Flight
                ],
                'Insurance': [
                    'insurance_destination', 'insurance_country', 'insurance_duration',
                    'insurance_plan_type', 'insurance_travel_date', 'insurance_payable', 
                    'insurance_receivable', 'insurance_advance_tax', 'insurance_pax_type', 
                    'insurance_title', 'insurance_first_name', 'insurance_f_name', 'insurance_last_name'
                ],
                'Hotel': [
                    'total_rooms', 'hotel_pax_type', 'hotel_title', 'hotel_first_name', 'hotel_last_name',
                    'hotel_name', 'room_type', 'board_type', 'nationality', 'check_in', 'check_out',
                    'curr_type', 'curr_pay', 'curr_rec', 'pkr_pay', 'pkr_rec', 'total', 'type_of_currency'
                ],
                'Transfer': [
                    'transfer_pax_type', 'transfer_title', 'transfer_first_name', 'transfer_f_name', 'transfer_last_name',
                    'pickup_location', 'dropoff_location', 'pickup_date', 'dropoff_date', 
                    'transfer_curr_type', 'transfer_curr_pay', 'transfer_curr_rec', 'transfer_pkr_pay', 'transfer_pkr_rec'
                ],
                'Activity': [
                    'activity_pax_type', 'activity_title', 'activity_first_name', 'activity_f_name', 'activity_last_name',
                    'activity_curr_type', 'activity_curr_pay', 'activity_curr_rec', 'activity_pkr_pay', 'activity_pkr_rec',
                    'activity_destination_city', 'activity_tour_name', 'activity_date'
                ],
                'Umrah Visa': ['umrah_country'],
                'Visa': [
                    'visa_country', 'visa_description', 'visa_passenger_type', 
                    'visa_payable', 'visa_receivable', 'visa_complete_name', 'visa_nationality', 'visa_passport_no'
                ],
                'General Invoice': [
                    'general_pax_type', 'general_title', 'general_first_name', 'general_f_name', 'general_last_name',
                    'date_of_birth', 'general_passport_no', 'general_receivable', 'general_payable', 'general_description'
                ]
            };

            // === SHOW SECTIONS + FIELDS ===
            if (serviceType === 'Flight') {
                $('.pax-section, .segment-section, .fare-section').show();
                fieldGroups['Flight'].forEach(f => $('#id_' + f).closest('.form-row').show());
                // PNR is always visible in General Info for Flight
                $('#id_pnr').closest('.form-row').show();
            }
            else if (serviceType === 'Visa') {
                $('.pax-section, .visa-section').show();
                fieldGroups['Visa'].forEach(f => $('#id_' + f).closest('.form-row').show());
            }
            else if (serviceType === 'Insurance') {
                $('.pax-section, .insurance-section').show();
                fieldGroups['Insurance'].forEach(f => $('#id_' + f).closest('.form-row').show());
            }
            else if (serviceType === 'Hotel') {
                $('.pax-section, .hotel-section').show();
                fieldGroups['Hotel'].forEach(f => $('#id_' + f).closest('.form-row').show());
            }
            else if (serviceType === 'Transfer') {
                $('.pax-section, .transfer-section').show();
                fieldGroups['Transfer'].forEach(f => $('#id_' + f).closest('.form-row').show());
            }
            else if (serviceType === 'Activity') {
                $('.pax-section, .activity-section').show();
                fieldGroups['Activity'].forEach(f => $('#id_' + f).closest('.form-row').show());
            }
            else if (serviceType === 'General Invoice') {
                $('.pax-section, .general-section').show();
                fieldGroups['General Invoice'].forEach(f => $('#id_' + f).closest('.form-row').show());
            }
            else if (serviceType === 'Umrah Visa') {
                $('.umrah-section').show();
                fieldGroups['Umrah Visa'].forEach(f => $('#id_' + f).closest('.form-row').show());
            }

            // Recalculate totals
            if (typeof window.recalcTotals === 'function') {
                setTimeout(window.recalcTotals, 50);
            }
        }

        // Initial toggle
        toggleFields();

        // On change
        $('#id_service_type').on('change', toggleFields);

    });
})(django.jQuery);