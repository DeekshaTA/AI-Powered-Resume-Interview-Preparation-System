import React from 'react';
import { BrowserRouter, Routes, Route } from 'react-router-dom';
import Navigation from './components/Navigation';
import Home from './pages/Home';
import ResumeAnalysis from './pages/ResumeAnalysis';
import ATSScore from './pages/ATSScore';
import MockInterview from './pages/MockInterview';
import './App.css';

function App() {
  return (
    <BrowserRouter>
      <div className="app">
        <Navigation />
        <main className="main-content">
          <Routes>
            <Route path="/" element={<Home />} />
            <Route path="/resume-analysis" element={<ResumeAnalysis />} />
            <Route path="/ats-score" element={<ATSScore />} />
            <Route path="/mock-interview" element={<MockInterview />} />
          </Routes>
        </main>
      </div>
    </BrowserRouter>
  );
}

export default App;
