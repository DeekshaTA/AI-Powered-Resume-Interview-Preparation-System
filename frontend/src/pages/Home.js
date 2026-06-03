import React from 'react';
import { Link } from 'react-router-dom';
import Card from '../components/Card';
import './Home.css';

function Home() {
  const features = [
    {
      icon: '📊',
      title: 'Resume Analysis',
      description: 'Compare your resume with job descriptions, identify skill gaps, and get AI-powered improvement suggestions.',
      link: '/resume-analysis',
    },
    {
      icon: '⚡',
      title: 'ATS Score',
      description: 'Analyze your resume for ATS compatibility, keyword optimization, and formatting issues.',
      link: '/ats-score',
    },
    {
      icon: '🎤',
      title: 'Mock Interview',
      description: 'Practice interviews with AI-generated questions and get real-time feedback on your answers.',
      link: '/mock-interview',
    },
  ];

  return (
    <div className="home">
      <div className="container">
        <div className="hero">
          <h1>🚀 AI Resume & Interview Preparation System</h1>
          <p>Optimize your resume, improve your ATS score, and ace your interviews with AI-powered insights</p>
        </div>

        <div className="features-grid">
          {features.map((feature, index) => (
            <Link to={feature.link} key={index} className="feature-card-link">
              <Card className="feature-card">
                <div className="feature-icon">{feature.icon}</div>
                <h2>{feature.title}</h2>
                <p>{feature.description}</p>
                <button className="button button-primary">
                  Get Started →
                </button>
              </Card>
            </Link>
          ))}
        </div>

        <Card title="How It Works" className="how-it-works">
          <div className="steps">
            <div className="step">
              <div className="step-number">1</div>
              <h3>Upload Your Documents</h3>
              <p>Upload your resume and job description in PDF, DOCX, or TXT format</p>
            </div>
            <div className="step">
              <div className="step-number">2</div>
              <h3>Get AI Analysis</h3>
              <p>Our AI analyzes your documents and provides detailed insights and recommendations</p>
            </div>
            <div className="step">
              <div className="step-number">3</div>
              <h3>Apply Improvements</h3>
              <p>Accept or reject suggestions and save your improved resume</p>
            </div>
            <div className="step">
              <div className="step-number">4</div>
              <h3>Practice & Perfect</h3>
              <p>Conduct mock interviews and track your progress</p>
            </div>
          </div>
        </Card>
      </div>
    </div>
  );
}

export default Home;
