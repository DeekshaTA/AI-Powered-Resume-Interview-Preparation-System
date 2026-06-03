import React, { useState } from 'react';
import Card from '../components/Card';
import FileUpload from '../components/FileUpload';
import { atsService } from '../services/api';
import './ATSScore.css';

function ATSScore() {
  const [resumeFile, setResumeFile] = useState(null);
  const [analysis, setAnalysis] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const handleAnalyze = async () => {
    if (!resumeFile) {
      setError('Please upload a resume');
      return;
    }

    setLoading(true);
    setError(null);
    try {
      const result = await atsService.analyzeATS(resumeFile);
      setAnalysis(result);
    } catch (err) {
      setError(err?.error || err?.message || String(err) || 'Failed to analyze ATS');
    } finally {
      setLoading(false);
    }
  };

  const handleSave = async () => {
    try {
      await atsService.saveReport(analysis);
      alert('ATS report saved successfully!');
    } catch (err) {
      setError(err.message || 'Failed to save report');
    }
  };

  const getScoreColor = (score) => {
    if (score >= 85) return '#4caf50';
    if (score >= 70) return '#ffa500';
    if (score >= 40) return '#ff9800';
    return '#f44336';
  };

  const getScoreStatus = (score) => {
    if (score >= 85) return 'Excellent';
    if (score >= 70) return 'Good';
    if (score >= 40) return 'Fair';
    return 'Poor';
  };

  return (
    <div className="ats-score">
      <div className="container">
        <h1>⚡ ATS Score Analysis</h1>

        <Card title="Upload Resume">
          <FileUpload
            label="Resume"
            accept=".pdf,.docx,.txt"
            onFileSelect={setResumeFile}
          />
          <button
            className="button button-primary"
            onClick={handleAnalyze}
            disabled={loading}
            style={{ width: '100%', marginTop: '15px' }}
          >
            {loading ? '⏳ Analyzing...' : '🔍 Calculate ATS Score'}
          </button>
        </Card>

        {error && <div className="error">{error}</div>}

        {analysis && (
          <>
            <Card title="ATS Score Result">
              <div className="score-container">
                <div className="score-circle" style={{ borderColor: getScoreColor(analysis.ats_score) }}>
                  <div className="score-value">{analysis.ats_score}</div>
                  <div className="score-max">/100</div>
                </div>
                <div className="score-status">
                  <h3 style={{ color: getScoreColor(analysis.ats_score) }}>
                    {getScoreStatus(analysis.ats_score)}
                  </h3>
                  <p>Your resume has a {getScoreStatus(analysis.ats_score).toLowerCase()} ATS compatibility score</p>
                </div>
              </div>
            </Card>

            <div className="grid grid-2">
              {analysis.strengths && (
                <Card title="✅ Strengths">
                  <ul className="list">
                    {analysis.strengths.map((strength, idx) => (
                      <li key={idx}>{strength}</li>
                    ))}
                  </ul>
                </Card>
              )}

              {analysis.weaknesses && (
                <Card title="⚠️ Weaknesses">
                  <ul className="list">
                    {analysis.weaknesses.map((weakness, idx) => (
                      <li key={idx}>{weakness}</li>
                    ))}
                  </ul>
                </Card>
              )}
            </div>

            {analysis.keywords_to_add && (
              <Card title="🔑 Keywords to Add">
                <div className="keywords">
                  {analysis.keywords_to_add.map((keyword, idx) => (
                    <span key={idx} className="keyword-tag">{keyword}</span>
                  ))}
                </div>
              </Card>
            )}

            {analysis.formatting_issues && analysis.formatting_issues.length > 0 && (
              <Card title="⚙️ Formatting Issues">
                <ul className="list">
                  {analysis.formatting_issues.map((issue, idx) => (
                    <li key={idx} className="issue">{issue}</li>
                  ))}
                </ul>
              </Card>
            )}

            <div style={{ marginTop: '20px' }}>
              <button
                className="button button-primary"
                onClick={handleSave}
                style={{ width: '100%' }}
              >
                💾 Save ATS Report
              </button>
            </div>
          </>
        )}
      </div>
    </div>
  );
}

export default ATSScore;
