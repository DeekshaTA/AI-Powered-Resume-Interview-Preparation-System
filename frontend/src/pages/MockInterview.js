import React, { useState } from 'react';
import Card from '../components/Card';
import FileUpload from '../components/FileUpload';
import { interviewService } from '../services/api';
import './MockInterview.css';

function MockInterview() {
  const [currentQuestion, setCurrentQuestion] = useState(0);
  const [questions, setQuestions] = useState([]);
  const [answers, setAnswers] = useState({});
  const [interviewId, setInterviewId] = useState(null);
  const [started, setStarted] = useState(false);
  const [completed, setCompleted] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [report, setReport] = useState(null);
  const [latestEvaluation, setLatestEvaluation] = useState(null);
  const [answerSubmitted, setAnswerSubmitted] = useState(false);

  const handleStart = async () => {
    setLoading(true);
    setError(null);
    try {
      // If resume uploaded, send it to backend to infer skills and level
      let result;
      if (resumeFile) {
        result = await interviewService.generateQuestionsWithResume(resumeFile, roleSpecific, selectedRole, 5);
      } else {
        const skills = ['Python', 'JavaScript', 'React', 'Node.js'];
        result = await interviewService.generateQuestions(skills, 'mid', 5);
      }
      const generatedQuestions = Array.isArray(result.questions) ? result.questions : [];
      if (!generatedQuestions.length) {
        throw new Error('No interview questions could be generated. Please try again or use a different resume.');
      }
      setQuestions(generatedQuestions);
      setInterviewId(result.interviewId || null);
      if (result.suggestedRoles) {
        setSuggestedRoles(result.suggestedRoles);
        try { localStorage.setItem('suggestedRoles', JSON.stringify(result.suggestedRoles)); } catch(e){}
      }
      // Show inferred info to user
      if (result.inferredLevel) setError(null);
      setStarted(true);
      setCompleted(false);
      setReport(null);
      setLatestEvaluation(null);
      setAnswerSubmitted(false);
    } catch (err) {
      setError(err.error || err.message || 'Failed to generate questions');
    } finally {
      setLoading(false);
    }
  };

  const [resumeFile, setResumeFile] = useState(null);
  const [roleSpecific, setRoleSpecific] = useState(false);
  const [selectedRole, setSelectedRole] = useState('');
  const [suggestedRoles, setSuggestedRoles] = useState([]);
  const [rolesLoading, setRolesLoading] = useState(false);
  React.useEffect(() => {
    try {
      const saved = localStorage.getItem('selectedRole');
      if (saved) {
        setSelectedRole(saved);
        setRoleSpecific(true);
      }
      const savedList = localStorage.getItem('suggestedRoles');
      if (savedList) {
        try { setSuggestedRoles(JSON.parse(savedList)); } catch(e){ setSuggestedRoles([]); }
      }
    } catch (e) {
      // ignore
    }
  }, []);

  // Fetch suggested roles for an uploaded resume
  const fetchSuggestedRoles = async (file) => {
    if (!file) return;
    setRolesLoading(true);
    try {
      const result = await interviewService.getSuggestedRoles(file);
      if (result && result.suggestedRoles) {
        setSuggestedRoles(result.suggestedRoles);
        try { localStorage.setItem('suggestedRoles', JSON.stringify(result.suggestedRoles)); } catch(e){}
        if (!selectedRole && result.suggestedRoles.length) setSelectedRole(result.suggestedRoles[0]);
      }
    } catch (e) {
      console.error('Suggest roles error', e);
    } finally {
      setRolesLoading(false);
    }
  };

  const handleAnswerChange = (e) => {
    setAnswers({
      ...answers,
      [currentQuestion]: e.target.value,
    });
  };

  const submitCurrentAnswer = async () => {
    const question = questions[currentQuestion];
    const answer = answers[currentQuestion];

    if (!question || !answer) {
      return null;
    }

    try {
      const result = await interviewService.submitAnswer(interviewId, question.id || currentQuestion + 1, answer);
      if (result && result.evaluation) {
        setLatestEvaluation(result.evaluation);
        setAnswerSubmitted(true);
      }
      return result;
    } catch (err) {
      setError(err.error || err.message || 'Failed to submit answer');
      return null;
    }
  };

  const handleNext = async () => {
    setError(null);

    if (answerSubmitted) {
      if (currentQuestion < questions.length - 1) {
        setCurrentQuestion(currentQuestion + 1);
        setLatestEvaluation(null);
        setAnswerSubmitted(false);
      } else {
        handleFinish();
      }
      return;
    }

    const submission = await submitCurrentAnswer();
    if (submission === null) {
      return;
    }
  };

  const handlePrevious = () => {
    if (currentQuestion > 0) {
      setCurrentQuestion(currentQuestion - 1);
      setLatestEvaluation(null);
      setAnswerSubmitted(false);
    }
  };

  const handleFinish = async () => {
    setLoading(true);
    setError(null);
    try {
      const reportData = await interviewService.getReport(interviewId);
      setReport(reportData);
      setCompleted(true);
    } catch (err) {
      setError(err.error || err.message || 'Failed to generate report');
    } finally {
      setLoading(false);
    }
  };

  if (!started) {
    return (
      <div className="mock-interview">
        <div className="container">
          <h1>🎤 Mock Interview</h1>
          <Card className="intro-card">
            <div className="intro-content">
              <h2>Practice Your Interview Skills</h2>
              <p>Get ready for your upcoming interviews with AI-generated questions and real-time feedback.</p>
              <div style={{ marginTop: 16 }}>
                <FileUpload label="Upload Resume (optional)" accept=".pdf,.docx,.txt" onFileSelect={(f)=>{ setResumeFile(f); fetchSuggestedRoles(f); }} />
                {resumeFile && <div className="info">📁 Selected: {resumeFile.name}</div>}
                {selectedRole && (
                  <div className="info" style={{ marginTop: 8 }}>
                    🎯 Suggested role: {selectedRole} (saved)
                  </div>
                )}

                <div style={{ marginTop: 12 }}>
                  <label style={{ marginRight: 8 }}>
                    <input type="radio" name="roleType" checked={!roleSpecific} onChange={() => setRoleSpecific(false)} /> General
                  </label>
                  <label style={{ marginLeft: 12 }}>
                    <input
                      type="radio"
                      name="roleType"
                      checked={roleSpecific}
                      onChange={() => {
                        setRoleSpecific(true);
                        if (!selectedRole && suggestedRoles && suggestedRoles.length > 0) setSelectedRole(suggestedRoles[0]);
                      }}
                    /> Role-specific
                  </label>
                </div>

                {roleSpecific && (
                  <div style={{ marginTop: 8 }}>
                    <label>Role: </label>
                    <select value={selectedRole} onChange={(e) => setSelectedRole(e.target.value)}>
                      {rolesLoading ? (
                        <option>Loading...</option>
                      ) : (
                        <>
                          <option value="">Select role</option>
                          {(suggestedRoles && suggestedRoles.length > 0 ? suggestedRoles : ['General Interview']).map((r) => (
                            <option key={r} value={r}>{r}</option>
                          ))}
                        </>
                      )}
                    </select>
                  </div>
                )}
              </div>
              <div className="features-list">
                <div className="feature">
                  <span className="icon">✨</span>
                  <span>AI-Generated Questions</span>
                </div>
                <div className="feature">
                  <span className="icon">⚡</span>
                  <span>Real-Time Feedback</span>
                </div>
                <div className="feature">
                  <span className="icon">📊</span>
                  <span>Performance Report</span>
                </div>
                <div className="feature">
                  <span className="icon">🎯</span>
                  <span>Improvement Tips</span>
                </div>
              </div>
              <button
                className="button button-primary"
                onClick={handleStart}
                disabled={loading}
                style={{ marginTop: '20px', padding: '15px 30px', fontSize: '16px' }}
              >
                {loading ? '⏳ Generating...' : '🚀 Start Interview'}
              </button>
            </div>
          </Card>
        </div>
      </div>
    );
  }

  if (completed || report) {
    return (
      <div className="mock-interview">
        <div className="container">
          <h1>🎤 Interview Complete</h1>
          <Card title="📊 Your Report">
            {report ? (
              <div className="report">
                <div className="report-score">
                  <h3>Overall Score: {report.overall_score || 0}%</h3>
                </div>
                {report.feedback && (
                  <div className="report-section">
                    <h4>Feedback:</h4>
                    <p>{report.feedback}</p>
                  </div>
                )}
                {report.strengths && (
                  <div className="report-section">
                    <h4>Strengths:</h4>
                    <ul>
                      {report.strengths.map((strength, idx) => (
                        <li key={idx}>{strength}</li>
                      ))}
                    </ul>
                  </div>
                )}
                {report.areas_for_improvement && (
                  <div className="report-section">
                    <h4>Areas for Improvement:</h4>
                    <ul>
                      {report.areas_for_improvement.map((area, idx) => (
                        <li key={idx}>{area}</li>
                      ))}
                    </ul>
                  </div>
                )}
              </div>
            ) : (
              <div className="loading">⏳ Generating your report...</div>
            )}
          </Card>
        </div>
      </div>
    );
  }

  if (started && !loading && !questions.length) {
    return (
      <div className="mock-interview">
        <div className="container">
          <div className="error" style={{ padding: '30px', textAlign: 'center' }}>
            ❌ Unable to start the interview. Please try again or refresh the page.
          </div>
          <button className="button button-primary" onClick={() => window.location.reload()}>
            Retry
          </button>
        </div>
      </div>
    );
  }

  if (!questions.length) {
    return <div className="mock-interview"><div className="container loading">⏳ Loading interview...</div></div>;
  }

  const question = questions[currentQuestion];

  return (
    <div className="mock-interview">
      <div className="container">
        <h1>🎤 Mock Interview</h1>

        <div className="progress-bar">
          <div className="progress" style={{ width: `${((currentQuestion + 1) / questions.length) * 100}%` }}></div>
        </div>

        <Card title={`Question ${currentQuestion + 1} of ${questions.length}`}>
          <div className="question-content">
            <h3 className="question-text">{question.question || question}</h3>
            <textarea
              className="answer-input"
              placeholder="Type your answer here..."
              value={answers[currentQuestion] || ''}
              onChange={handleAnswerChange}
            />
            {latestEvaluation && (
              <div className="evaluation-panel" style={{ marginTop: '20px', padding: '16px', border: '1px solid #ddd', borderRadius: '10px', background: '#f8f9ff' }}>
                <h4 style={{ marginBottom: '12px' }}>AI Feedback</h4>
                {latestEvaluation.feedback && <p style={{ marginBottom: '10px' }}>{latestEvaluation.feedback}</p>}
                {latestEvaluation.strengths && latestEvaluation.strengths.length > 0 && (
                  <div style={{ marginBottom: '10px' }}>
                    <strong>Strengths:</strong>
                    <ul style={{ margin: '8px 0 0 16px' }}>
                      {latestEvaluation.strengths.map((item, idx) => (
                        <li key={idx}>{item}</li>
                      ))}
                    </ul>
                  </div>
                )}
                {latestEvaluation.areas_for_improvement && latestEvaluation.areas_for_improvement.length > 0 && (
                  <div>
                    <strong>Improvement areas:</strong>
                    <ul style={{ margin: '8px 0 0 16px' }}>
                      {latestEvaluation.areas_for_improvement.map((item, idx) => (
                        <li key={idx}>{item}</li>
                      ))}
                    </ul>
                  </div>
                )}
              </div>
            )}
            <div className="question-actions">
              <button
                className="button button-secondary"
                onClick={handlePrevious}
                disabled={currentQuestion === 0}
              >
                ← Previous
              </button>
              <button
                className="button button-primary"
                onClick={handleNext}
              >
                {answerSubmitted ? (currentQuestion === questions.length - 1 ? '✓ Finish' : 'Continue →') : 'Submit Answer'}
              </button>
            </div>
          </div>
        </Card>

        {error && <div className="error">{error}</div>}
      </div>
    </div>
  );
}

export default MockInterview;
