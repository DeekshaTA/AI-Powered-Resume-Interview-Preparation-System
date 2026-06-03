import React, { useState } from 'react';
import Card from '../components/Card';
import FileUpload from '../components/FileUpload';
import { resumeService } from '../services/api';
import './ResumeAnalysis.css';

function ResumeAnalysis() {
  const [resumeFile, setResumeFile] = useState(null);
  const [jdFile, setJdFile] = useState(null);
  const [analysis, setAnalysis] = useState(null);
  const [improvements, setImprovements] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const handleAnalyze = async () => {
    if (!resumeFile || !jdFile) {
      setError('Please upload both resume and job description');
      return;
    }

    setLoading(true);
    setError(null);
    try {
      const result = await resumeService.analyzeResume(resumeFile, jdFile);
      setAnalysis(result);
      setImprovements(result.improvements || []);
    } catch (err) {
      setError(err?.error || err?.message || String(err) || 'Failed to analyze resume');
    } finally {
      setLoading(false);
    }
  };

  const handleAccept = async (improvementId) => {
    try {
      await resumeService.acceptImprovement(improvementId);
      setImprovements(improvements.map(imp =>
        imp.id === improvementId ? { ...imp, accepted: true } : imp
      ));
    } catch (err) {
      setError(err.message || 'Failed to accept improvement');
    }
  };

  const handleSave = async () => {
    try {
      await resumeService.saveResume(improvements);
      setError(null);
      alert('Resume saved successfully!');
    } catch (err) {
      setError(err.message || 'Failed to save resume');
    }
  };

  return (
    <div className="resume-analysis">
      <div className="container">
        <h1>📊 Resume & JD Analysis</h1>

        <Card title="Upload Documents">
          <div className="grid grid-2">
            <div>
              <FileUpload
                label="Resume"
                accept=".pdf,.docx,.txt"
                onFileSelect={setResumeFile}
              />
              {resumeFile && (
                <div className="info" style={{ marginTop: '8px' }}>
                  📁 Selected: {resumeFile.name}
                </div>
              )}
            </div>

            <div>
              <FileUpload
                label="Job Description"
                accept=".pdf,.docx,.txt"
                onFileSelect={setJdFile}
              />
              {jdFile && (
                <div className="info" style={{ marginTop: '8px' }}>
                  📁 Selected: {jdFile.name}
                </div>
              )}
            </div>
          </div>
          <button
            className="button button-primary"
            onClick={handleAnalyze}
            disabled={loading}
          >
            {loading ? '⏳ Analyzing...' : '🔍 Analyze Resume vs JD'}
          </button>
        </Card>

        {error && <div className="error">{error}</div>}

        {analysis && (
          <>
            <Card title="Analysis Results">
              <div className="metrics">
                <div className="metric">
                  <div className="metric-label">Match Score</div>
                  <div className="metric-value">{analysis.match_score || 0}%</div>
                </div>
                <div className="metric">
                  <div className="metric-label">Matching Skills</div>
                  <div className="metric-value">{analysis.matching_skills?.length || 0}</div>
                </div>
                <div className="metric">
                  <div className="metric-label">Missing Skills</div>
                  <div className="metric-value">{analysis.missing_skills?.length || 0}</div>
                </div>
              </div>
            </Card>
            
            {/* Suggested roles based on detected skills */}
            <Card title="Suggested Roles">
              <div style={{ display: 'flex', gap: 12, flexWrap: 'wrap', alignItems: 'center' }}>
                {(() => {
                  const skills = analysis.matching_skills || [];
                  const skillList = Array.isArray(skills) ? skills : Object.keys(skills || {});

                  const suggestions = [];
                  const lower = (s) => (typeof s === 'string' ? s.toLowerCase() : '');
                  if (skillList.some(s => /react|frontend|javascript|css|html/.test(lower(s)))) suggestions.push('Frontend Developer');
                  if (skillList.some(s => /node|express|django|flask|backend|java|python/.test(lower(s)))) suggestions.push('Backend Developer');
                  if (skillList.some(s => /fullstack|react|node|express|django|flask/.test(lower(s)))) suggestions.push('Fullstack Developer');
                  if (skillList.some(s => /data|machine learning|ml|pandas|numpy|tensorflow|scikit/.test(lower(s)))) suggestions.push('Data Scientist');
                  if (skillList.some(s => /aws|azure|gcp|devops|docker|kubernetes/.test(lower(s)))) suggestions.push('DevOps Engineer');

                  if (suggestions.length === 0) suggestions.push('General Interview (based on resume)');

                  // persist suggested roles
                  try { localStorage.setItem('suggestedRoles', JSON.stringify(suggestions)); } catch(e) {}
                  return suggestions.map((role) => (
                    <button
                      key={role}
                      className="button button-secondary"
                      onClick={() => {
                        localStorage.setItem('selectedRole', role);
                        alert(`Saved role '${role}' for Mock Interview`);
                      }}
                    >
                      {role}
                    </button>
                  ));
                })()}
              </div>
            </Card>
            {improvements.length > 0 && (
              <Card title="📝 Suggested Improvements">
                <div className="improvements-list">
                  {improvements.map((improvement) => (
                    <div key={improvement.id} className="improvement-item">
                      <div className="improvement-header">
                        <span className={`priority ${improvement.priority}`}>
                          {improvement.priority.toUpperCase()}
                        </span>
                        <span className="category">{improvement.category}</span>
                      </div>
                      <div className="improvement-content">
                        <div className="improvement-section">
                          <h4>Current:</h4>
                          <pre>{improvement.current}</pre>
                        </div>
                        <div className="improvement-section">
                          <h4>Suggested:</h4>
                          <pre>{improvement.suggested}</pre>
                        </div>
                        <div className="improvement-section">
                          <h4>Reason:</h4>
                          <p>{improvement.reason}</p>
                        </div>
                      </div>
                      <div className="improvement-actions">
                        <button
                          className="button button-primary"
                          onClick={() => handleAccept(improvement.id)}
                          disabled={improvement.accepted}
                        >
                          ✅ {improvement.accepted ? 'Accepted' : 'Accept'}
                        </button>
                      </div>
                    </div>
                  ))}
                </div>
                <button
                  className="button button-primary"
                  onClick={handleSave}
                  style={{ marginTop: '20px', width: '100%' }}
                >
                  💾 Save Improved Resume
                </button>
              </Card>
            )}
          </>
        )}
      </div>
    </div>
  );
}

export default ResumeAnalysis;

