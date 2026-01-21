$(document).ready(function() {
    // Initial hide/show based on current trip_type
    var tripType = $('#id_trip_type').val();
    updateFields(tripType);

    // Handle change event
    $('#id_trip_type').change(function() {
        var selectedTripType = $(this).val();
        updateFields(selectedTripType);
    });

    function updateFields(tripType) {
        // Hide all fields first
        $('[id^="id_"]').parent().hide();

        // Show fields based on trip type
        if (tripType) {
            var fieldsToShow = [];
            if (tripType === 'Round Trip') {
                fieldsToShow = ['from_location', 'to_location', 'from_date', 'to_date', 'travel_class'];
            } else if (tripType === 'One Way') {
                fieldsToShow = ['from_location', 'to_location', 'from_date', 'travel_class'];
            } else if (tripType === 'Multiple Destination') {
                fieldsToShow = ['from_location', 'to_location', 'from_date', 'travel_class'];
                // Add logic for multiple segments if needed (e.g., show a segment form)
            }

            $.each(fieldsToShow, function(index, field) {
                $('#id_' + field).parent().show();
            });
        }
    }
});