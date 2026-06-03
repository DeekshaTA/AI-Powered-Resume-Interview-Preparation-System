import React from 'react';
import { Link } from 'react-router-dom';
import './Navigation.css';

function Navigation() {
  return (
    <nav className="navbar">
      <div className="container">
        <div className="navbar-content">
          <Link to="/" className="navbar-brand">
            <span className="logo">📄</span>
            <span className="title">AI Resume & Interview POC</span>
          </Link>
          <ul className="nav-links">
            <li><Link to="/">Home</Link></li>
            <li><Link to="/resume-analysis">Resume Analysis</Link></li>
            <li><Link to="/ats-score">ATS Score</Link></li>
            <li><Link to="/mock-interview">Mock Interview</Link></li>
          </ul>
        </div>
      </div>
    </nav>
  );
}

export default Navigation;
