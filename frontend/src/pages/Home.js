import React, { useState } from "react";
import "./Home.css";
import {
  FaMapMarkerAlt,
  FaEnvelope,
  FaPhoneAlt,
  FaClock,
  FaSignInAlt,
  FaUserPlus,
} from "react-icons/fa";
import LoginModal from "./LoginModal";  // Make sure LoginModal handles roles
import RegisterModal from "./RegisterModal";
import SideMenuButton from "./SideMenu";
import logo from "../logo.png";
import img01 from "../img01.png";
import img02 from "../img02.png";
import visaImg from "../visaImg.png";
import umrahImg from "../umrahImg.png";
import airlineImg from "../airlineImg.png";
import airarabia from "../airarabia.png";
import airblue from "../airblue.png";
import airsial from "../airsial.png";
import flydubai from "../flydubai.png";
import flyjinnah from "../flyjinnah.png";
import pia from "../pia.png";
import salam from "../salam.png";
import sereneair from "../sereneair.png";
import footerimg01 from "../footerimg01.png";
import footerimg02 from "../footerimg02.png";
import footerimg03 from "../footerimg03.png";
import footerimg04 from "../footerimg04.png";
import footerimg05 from "../footerimg05.png";
import footerimg06 from "../footerimg06.png";

function Home() {
  const [showLogin, setShowLogin] = useState(false);
  const [showRegister, setShowRegister] = useState(false);
  const [userRole, setUserRole] = useState(null);  // Track logged-in user role

  const airlines = [airarabia, airblue, airsial, flydubai, flyjinnah, pia, salam, sereneair];
  const memberships = [footerimg01, footerimg02, footerimg03, footerimg04, footerimg05, footerimg06];

  // Handle user role after login (can be extended to have different role checks)
  const handleLoginSuccess = (role) => {
    setUserRole(role);
    setShowLogin(false);
    alert(`Logged in as ${role}`);
  };

  return (
    <div className="home-container">
      {/* Top Bar */}
      <div className="top-bar">
        <div className="side-menu-wrapper">
          <SideMenuButton />
        </div>
        <a href="https://www.google.com/maps?q=Near+Chamman+Ice+Cream+Circular+Road,+Narowal" target="_blank" rel="noopener noreferrer">
          <FaMapMarkerAlt className="icon" /> Near Chamman Ice Cream Circular Road, Narowal
        </a>
        <a href="mailto:ticketing@alnamaltravel.com">
          <FaEnvelope className="icon" /> ticketing@alnamaltravel.com
        </a>
      </div>

      {/* Header */}
      <header className="main-header">
        <div className="logo">
          <img src={logo} alt="Al Namal Travel" />
        </div>

        <div className="header-contact">
          <div>
            <FaPhoneAlt className="icon" /> Contact us<br />03077777812
          </div>
          <div>
            <FaClock className="icon" /> Working Time<br />Mon - Sat: 9:00 - 18:00
          </div>
        </div>

        <div className="auth-buttons">
          {userRole ? (
            <span>Welcome, {userRole}</span>  // Display the logged-in role
          ) : (
            <>
              <button className="login-btn" onClick={() => setShowLogin(true)}>
                <FaSignInAlt /><span className="btn-text">Login</span>
              </button>
              <button className="signup-btn" onClick={() => setShowRegister(true)}>
                <FaUserPlus /><span className="btn-text">Register</span>
              </button>
            </>
          )}
        </div>
      </header>

      {/* Hero */}
      <div className="hero-section" style={{
        backgroundImage: `url(${img01})`,
        backgroundSize: "cover",
        backgroundPosition: "center",
        height: "80vh",
        display: "flex",
        flexDirection: "column",
        justifyContent: "center",
        alignItems: "center",
        color: "white",
        textAlign: "center",
      }}>
        <h1>Explore the World with Us</h1>
        <p>Your trusted travel partner for unforgettable experiences</p>
      </div>

      {/* About Section */}
      <div className="logo-text-container">
        <div className="logo-div">
          <img src={img02} alt="Al Namal Travel" />
        </div>
        <div className="text-div">
          <h2>We Are Here to Solution</h2>
          <p>
            Al Namal Travel Aviation's Located In Narowal. We have been in the market for the last 7 years...
          </p>
        </div>
      </div>

      {/* Services */}
      <div className="services-container">
        <h2 className="services-heading">Our Services</h2>
        <div className="services-content">
          <div className="service-item">
            <img src={visaImg} alt="Visas" className="service-img" />
            <h3>Visas & Tours Management</h3>
            <p>Deal Only Visit Visas</p>
          </div>
          <div className="service-item">
            <img src={umrahImg} alt="Umrah" className="service-img" />
            <h3>Umrah Services</h3>
            <p>Accommodation, Transportation</p>
          </div>
          <div className="service-item">
            <img src={airlineImg} alt="Airline" className="service-img" />
            <h3>Airline Ticketing</h3>
            <p>B2B & B2C</p>
          </div>
        </div>
      </div>

      {/* Partners */}
      <div className="partners-container">
        <h2 className="partners-heading">Our Partners</h2>
        <div className="scroll-container">
          <div className="scroll-content">
            {airlines.concat(airlines).map((airline, idx) => (
              <img key={idx} src={airline} alt={`Airline ${idx}`} className="scroll-image" />
            ))}
          </div>
        </div>
      </div>

      {/* Footer */}
      <footer className="footer-container">
        <div className="footer-content">
          <h3>CONTACT US</h3>
          <div className="contact-info">
            <p><FaEnvelope className="icon" /> Email: <a href="mailto:ticketing@alnamaltravel.com">ticketing@alnamaltravel.com</a></p>
            <p><FaPhoneAlt className="icon" /> Phone: <a href="tel:03077777812">03077777812</a></p>
            <p><FaMapMarkerAlt className="icon" /> Address: Near Chamman Ice Cream Circular Road, Narowal</p>
          </div>
          <div className="partner-logos">
            <h2><strong>Our Memberships & Affiliations</strong></h2>
            <div className="logo-row">
              {memberships.map((logo, index) => (
                <img key={index} src={logo} alt={`Membership ${index}`} className="logo-image" />
              ))}
            </div>
          </div>
        </div>
      </footer>

      {/* Modals */}
      {showLogin && <LoginModal closeModal={() => setShowLogin(false)} onLoginSuccess={handleLoginSuccess} />}
      {showRegister && <RegisterModal closeModal={() => setShowRegister(false)} />}
    </div>
  );
}

export default Home;
