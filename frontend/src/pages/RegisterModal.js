import React, { useState } from "react";
import {
  FaBuilding,
  FaUserTie,
  FaGlobe,
  FaMapMarkerAlt,
  FaEnvelope,
  FaMobileAlt,
  FaLock,
  FaTimes,
} from "react-icons/fa";
import "./RegisterModal.css";
import logo from '../logo.png';


const countries = [
  "Afghanistan", "Albania", "Algeria", "Andorra", "Angola", "Argentina", "Armenia", "Australia",
  "Austria", "Azerbaijan", "Bahamas", "Bahrain", "Bangladesh", "Barbados", "Belarus", "Belgium",
  "Belize", "Benin", "Bhutan", "Bolivia", "Bosnia", "Botswana", "Brazil", "Brunei", "Bulgaria",
  "Burkina Faso", "Burundi", "Cambodia", "Cameroon", "Canada", "Cape Verde", "Chad", "Chile", "China",
  "Colombia", "Comoros", "Congo", "Costa Rica", "Croatia", "Cuba", "Cyprus", "Czech Republic",
  "Denmark", "Djibouti", "Dominica", "Dominican Republic", "Ecuador", "Egypt", "El Salvador",
  "Equatorial Guinea", "Eritrea", "Estonia", "Eswatini", "Ethiopia", "Fiji", "Finland", "France",
  "Gabon", "Gambia", "Georgia", "Germany", "Ghana", "Greece", "Grenada", "Guatemala", "Guinea",
  "Guyana", "Haiti", "Honduras", "Hungary", "Iceland", "India", "Indonesia", "Iran", "Iraq", "Ireland",
  "Israel", "Italy", "Jamaica", "Japan", "Jordan", "Kazakhstan", "Kenya", "Kiribati", "Kuwait",
  "Kyrgyzstan", "Laos", "Latvia", "Lebanon", "Lesotho", "Liberia", "Libya", "Liechtenstein",
  "Lithuania", "Luxembourg", "Madagascar", "Malawi", "Malaysia", "Maldives", "Mali", "Malta",
  "Mauritania", "Mauritius", "Mexico", "Moldova", "Monaco", "Mongolia", "Montenegro", "Morocco",
  "Mozambique", "Myanmar", "Namibia", "Nauru", "Nepal", "Netherlands", "New Zealand", "Nicaragua",
  "Niger", "Nigeria", "North Korea", "North Macedonia", "Norway", "Oman", "Pakistan", "Palau",
  "Panama", "Paraguay", "Peru", "Philippines", "Poland", "Portugal", "Qatar", "Romania", "Russia",
  "Rwanda", "Saint Lucia", "Samoa", "San Marino", "Saudi Arabia", "Senegal", "Serbia", "Seychelles",
  "Sierra Leone", "Singapore", "Slovakia", "Slovenia", "Somalia", "South Africa", "South Korea",
  "Spain", "Sri Lanka", "Sudan", "Suriname", "Sweden", "Switzerland", "Syria", "Taiwan", "Tajikistan",
  "Tanzania", "Thailand", "Togo", "Tonga", "Trinidad & Tobago", "Tunisia", "Turkey", "Turkmenistan",
  "Tuvalu", "Uganda", "Ukraine", "United Arab Emirates", "United Kingdom", "United States", "Uruguay",
  "Uzbekistan", "Vanuatu", "Vatican City", "Venezuela", "Vietnam", "Yemen", "Zambia", "Zimbabwe"
];

const RegisterPage = ({ onClose }) => {
  const [formData, setFormData] = useState({
    officeName: "",
    officialName: "",
    country: "",
    city: "",
    contactEmail: "",
    mobile: "",
    password: "",
    repeatPassword: "",
  });

  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  const handleChange = (e) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value,
    });
    setError("");
    setSuccess("");
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (formData.password !== formData.repeatPassword) {
      setError("Passwords do not match");
      return;
    }

    try {
      const response = await fetch("http://localhost:8000/api/register/", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(formData),
      });

      const data = await response.json();
      if (!response.ok) throw new Error(data.error || "Something went wrong");

      setSuccess("Registration successful!");
      setFormData({
        officeName: "",
        officialName: "",
        country: "",
        city: "",
        contactEmail: "",
        mobile: "",
        password: "",
        repeatPassword: "",
      });
    } catch (err) {
      setError(err.message);
    }
  };

  return (
    <div className="register-modal-overlay">
      <div className="register-modal">
        <div className="register-left">
          <img src={logo} alt="Logo" className="register-logo" />
        </div>

        <div className="register-right">
          <button className="close-button" onClick={onClose}>
            <FaTimes />
          </button>

          <h2 className="register-heading">B2B Registration</h2>
          <h6>You will get the confirmation of your account activation soon.
          </h6> 

          {error && <p style={{ color: "red" }}>{error}</p>}
          {success && <p style={{ color: "green" }}>{success}</p>}

          <form className="register-form" onSubmit={handleSubmit}>
            {[
              { icon: <FaBuilding />, name: "officeName", placeholder: "Company Name", type: "text" },
              { icon: <FaUserTie />, name: "officialName", placeholder: "User Name", type: "text" },
              {
                icon: <FaGlobe />, name: "country", isSelect: true,
                options: countries.map((country) => (
                  <option key={country} value={country}>{country}</option>
                )),
              },
              { icon: <FaMapMarkerAlt />, name: "city", placeholder: "City", type: "text" },
              { icon: <FaEnvelope />, name: "contactEmail", placeholder: "Email", type: "email" },
              { icon: <FaMobileAlt />, name: "mobile", placeholder: "Mobile", type: "tel" },
              { icon: <FaLock />, name: "password", placeholder: "Password", type: "password" },
              { icon: <FaLock />, name: "repeatPassword", placeholder: "Repeat Password", type: "password" },
            ].map((field, i) => (
              <div className="input-container icon-input" key={i}>
                {field.icon}
                {field.isSelect ? (
                  <select name={field.name} value={formData[field.name]} onChange={handleChange} required>
                    <option value="">Select Country</option>
                    {field.options}
                  </select>
                ) : (
                  <input
                    type={field.type}
                    name={field.name}
                    placeholder={field.placeholder}
                    value={formData[field.name]}
                    onChange={handleChange}
                    required
                  />
                )}
              </div>
            ))}
            <button type="submit" className="submit-button">Register</button>
          </form>
          <footer className="register-footer">© Al Namal Travel Aviations</footer>
    </div>
  </div>
</div>
  );
};

export default RegisterPage;
