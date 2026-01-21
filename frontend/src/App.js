import React from "react";
import { BrowserRouter as Router, Routes, Route } from "react-router-dom";
import Home from "./pages/Home";            // new main page with modal logic
import Login from "./pages/LoginModal";    // optional standalone route
import Dashboard from "./pages/Dashboard";

function App() {
  return (
    <Router>
      <Routes>
        {/* Main page of the portal */}
        <Route path="/" element={<Home />} />

        {/* Optional direct login route (still functional) */}
        <Route path="/login" element={<Login />} />

        {/* Dashboard route after login */}
        <Route path="/dashboard" element={<Dashboard />} />
      </Routes>
    </Router>
  );
}

export default App;
