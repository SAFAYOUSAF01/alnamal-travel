import React, { useState } from 'react';
import './LoginModal.css';
import { FaUser, FaEnvelope, FaKey } from 'react-icons/fa';
import RegisterModal from './RegisterModal'; // Import RegisterModal

function LoginModal({ closeModal }) {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [rememberMe, setRememberMe] = useState(false);
  const [isOpen, setIsOpen] = useState(true);
  const [error, setError] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [showRegister, setShowRegister] = useState(false); // New state for register modal

  const handleLogin = async (e) => {
    e.preventDefault();
    setIsLoading(true);

    try {
      const response = await fetch('http://127.0.0.1:8000/api/login/', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ username: email, password }),
      });

      const data = await response.json();
      setIsLoading(false);

      if (response.ok) {
        localStorage.setItem('username', data.username);
        localStorage.setItem('role', data.role);

        if (data.role === 'superadmin') {
          window.location.href = '/dashboard/superadmin';
        } else if (data.role === 'staff') {
          window.location.href = '/dashboard/staff';
        } else if (data.role === 'agent') {
          window.location.href = '/dashboard/agent';
        } else {
          alert('Logged in, but no dashboard assigned for this role.');
        }

        setIsOpen(false);
        if (closeModal) closeModal();
      } else {
        setError(data.error || 'Login failed. Please try again.');
      }
    } catch (err) {
      setIsLoading(false);
      setError('Something went wrong. Please try again.');
      console.error(err);
    }
  };

  const handleClose = () => {
    setIsOpen(false);
    if (closeModal) closeModal();
  };

  return (
    <>
      {showRegister ? (
        <RegisterModal closeModal={() => setShowRegister(false)} />
      ) : (
        <div className={`modal-overlay ${isOpen ? 'open' : ''}`}>
          <div className="modal">
            <button className="close-btn" onClick={handleClose}>×</button>

            <div className="modal-icon">
              <FaUser size={40} />
            </div>

            <h2>Login</h2>

            {error && <p className="error-message">{error}</p>}

            <form onSubmit={handleLogin}>
              <div className="input-group">
                <FaEnvelope size={20} />
                <input
                  type="text"
                  placeholder="Email"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  required
                />
              </div>

              <div className="input-group">
                <FaKey size={20} />
                <input
                  type="password"
                  placeholder="Password"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  required
                />
              </div>

              <div className="extra-options">
                <label>
                  <input
                    type="checkbox"
                    checked={rememberMe}
                    onChange={(e) => setRememberMe(e.target.checked)}
                  />
                  Remember me
                </label>
                <a href=" #">Forgot Password?</a>
              </div>

              <button type="submit" disabled={isLoading}>
                {isLoading ? 'Logging in...' : 'LOGIN'}
              </button>
            </form>

            {/* Register prompt */}
            <p className="register-link">
              Not registered?{' '}
              <span
                onClick={() => setShowRegister(true)}
                style={{ color: 'blue', cursor: 'pointer' }}
              >
                Register
              </span>
            </p>
          </div>
        </div>
      )}
    </>
  );
}

export default LoginModal;
