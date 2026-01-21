import React from 'react';
import './Popup.css';

const PopupModal = ({ modalType, onClose, onTriggerLogin }) => {
  const handleTrigger = () => {
    if (onTriggerLogin) onTriggerLogin();
  };

  const renderInput = (type, placeholder) => (
    <div className="trip-input-field">
      <input
        type={type}
        placeholder={placeholder}
        onFocus={handleTrigger}
        onClick={handleTrigger}
        readOnly
      />
    </div>
  );

  const renderModalContent = () => {
    switch (modalType) {
      case 'Flight':
        return (
          <>
            <h3>Flight Booking</h3>
            <div className="trip-options">
              <button className="trip-btn active">Round trip</button>
              <button className="trip-btn">One-way</button>
              <button className="trip-btn">Multi-city</button>
            </div>
            <div className="trip-input-container">
              {renderInput('text', 'From (Select your Route)')}
              {renderInput('text', 'To (Select your Destination)')}
            </div>
          </>
        );

      case 'Hotel':
        return (
          <>
            <h3>Hotel Booking</h3>
            <div className="trip-input-container">
              {renderInput('text', 'Hotel Name')}
              {renderInput('text', 'Location')}
              {renderInput('date', 'Check-in Date')}
              {renderInput('number', 'Rooms')}
            </div>
          </>
        );

      case 'Visa':
        return (
          <>
            <h3>Visa Application</h3>
            <div className="trip-input-container">
              {renderInput('text', 'Full Name')}
              {renderInput('text', 'Nationality')}
              {renderInput('text', 'Destination')}
              {renderInput('text', 'Passport No')}
            </div>
          </>
        );

      case 'Import PNR':
        return (
          <>
            <h3>Import PNR</h3>
            <div className="trip-input-container">
              {renderInput('text', 'Enter PNR Number')}
              {renderInput('text', 'GDS System (e.g., Sabre)')}
            </div>
          </>
        );

      case 'Car Rental':
        return (
          <>
            <h3>Car Rental Booking</h3>
            <div className="trip-input-container">
              {renderInput('text', 'Pickup Location')}
              {renderInput('date', 'Pickup Date')}
              {renderInput('date', 'Return Date')}
            </div>
          </>
        );

      case 'Bus Ticket':
        return (
          <>
            <h3>Bus Ticket</h3>
            <div className="trip-input-container">
              {renderInput('text', 'From City')}
              {renderInput('text', 'To City')}
              {renderInput('date', 'Travel Date')}
            </div>
          </>
        );

      case 'Tour Packages':
        return (
          <>
            <h3>Tour Package Inquiry</h3>
            <div className="trip-input-container">
              {renderInput('text', 'Preferred Destination')}
              {renderInput('number', 'No. of Travelers')}
              {renderInput('date', 'Start Date')}
            </div>
          </>
        );

      case 'Insurance':
        return (
          <>
            <h3>Travel Insurance</h3>
            <div className="trip-input-container">
              {renderInput('text', 'Full Name')}
              {renderInput('date', 'Date of Birth')}
              {renderInput('text', 'Travel Destination')}
            </div>
          </>
        );

      case 'Offline Request':
        return (
          <>
            <h3>Manual Booking Request</h3>
            <div className="trip-input-container">
              {renderInput('text', 'Customer Name')}
              {renderInput('text', 'Request Type (Flight, Hotel, etc.)')}
              {renderInput('text', 'Details')}
            </div>
          </>
        );

      case 'Group Booking':
        return (
          <>
            <h3>Group Booking</h3>
            <div className="trip-input-container">
              {renderInput('number', 'Number of Passengers')}
              {renderInput('text', 'Destination')}
              {renderInput('date', 'Expected Travel Date')}
            </div>
          </>
        );

      case 'Finance':
        return (
          <>
            <h3>Finance Overview</h3>
            <div className="trip-input-container">
              {renderInput('text', 'Agent/Client Name')}
              {renderInput('number', 'Amount Paid/Received')}
              {renderInput('date', 'Transaction Date')}
            </div>
          </>
        );

      case 'My Bookings':
        return (
          <>
            <h3>Booking Lookup</h3>
            <div className="trip-input-container">
              {renderInput('text', 'Booking ID')}
              {renderInput('text', 'Email or Mobile No.')}
            </div>
          </>
        );

      default:
        return <p>No content available for this modal.</p>;
    }
  };

  return (
    <div className="trip-popup-overlay">
      <div className="trip-popup">
        <button className="trip-close-btn" onClick={onClose}>×</button>
        {renderModalContent()}
      </div>
    </div>
  );
};

export default PopupModal;
