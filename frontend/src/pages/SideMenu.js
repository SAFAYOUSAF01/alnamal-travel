import React, { useState } from 'react';
import './SideMenu.css';
import logo from '../img02.png';
import PopupModal from './Popup';
import LoginModal from './LoginModal'; // ✅ Import LoginModal

import {
  FaPlaneDeparture,
  FaSuitcase,
  FaCar,
  FaBus,
  FaGifts,
  FaTags,
  FaClipboardCheck,
  FaUsers,
  FaPassport,
  FaMoneyBillAlt,
  FaBars,
  FaTimes,
  FaBook,
} from 'react-icons/fa';

const SideMenu = () => {
  const [isMenuOpen, setIsMenuOpen] = useState(true);
  const [activeModal, setActiveModal] = useState(null);
  const [showLoginModal, setShowLoginModal] = useState(false);

  const toggleMenu = () => setIsMenuOpen(!isMenuOpen);
  const openModal = (type) => setActiveModal(type);
  const closeModal = () => setActiveModal(null);

  const handleTriggerLogin = () => {
    setShowLoginModal(true);
  };

  return (
    <>
      <button className="menu-toggle" onClick={toggleMenu}>
        {isMenuOpen ? <FaTimes /> : <FaBars />}
      </button>

      <div className={`side-menu ${isMenuOpen ? 'open' : 'closed'}`}>
        <div className="logo-section">
          <img src={logo} alt="Alnamal Travels Logo" className="logo" />
          <h2 className="portal-name">Alnamal Travels</h2>
        </div>

        <ul className="menu-list">
          <li onClick={() => openModal('Flight')}><FaPlaneDeparture className="icon" /><span>Flight</span></li>
          <li onClick={() => openModal('Import PNR')}><FaPlaneDeparture className="icon" /><span>Import PNR</span></li>
          <li onClick={() => openModal('Hotel')}><FaSuitcase className="icon" /><span>Hotel</span></li>
          <li onClick={() => openModal('Car Rental')}><FaCar className="icon" /><span>Car Rental</span></li>
          <li onClick={() => openModal('Bus Ticket')}><FaBus className="icon" /><span>Bus Ticket</span></li>
          <li onClick={() => openModal('Tour Packages')}><FaGifts className="icon" /><span>Tour Packages</span></li>
          <li onClick={() => openModal('Insurance')}><FaTags className="icon" /><span>Insurance</span></li>
          <li onClick={() => openModal('Visa')}><FaPassport className="icon" /><span>Visa</span></li>
          <li onClick={() => openModal('Offline Request')}><FaClipboardCheck className="icon" /><span>Offline Request</span></li>
          <li onClick={() => openModal('Group Booking')}><FaUsers className="icon" /><span>Group Booking</span></li>
          <li onClick={() => openModal('Finance')}><FaMoneyBillAlt className="icon" /><span>Finance</span></li>
          <li onClick={() => openModal('My Bookings')}><FaBook className="icon" /><span>My Bookings</span></li>
        </ul>
      </div>

      {activeModal && (
        <PopupModal
          modalType={activeModal}
          onClose={closeModal}
          onTriggerLogin={handleTriggerLogin} // 🔑 Trigger login from inside popup
        />
      )}

      {showLoginModal && (
        <LoginModal onClose={() => setShowLoginModal(false)} />
      )}
    </>
  );
};

export default SideMenu;
