import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_BASE_URL || 'http://localhost:5000';

const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 30000,
});

export const resumeService = {
  // Resume Analysis
  analyzeResume: async (resumeFile, jdFile) => {
    const formData = new FormData();
    formData.append('resume', resumeFile);
    formData.append('jd', jdFile);
    
    try {
      const response = await api.post('/api/resume/analyze', formData);
      return response.data;
    } catch (error) {
      throw error.response?.data || error.message;
    }
  },

  // Accept improvement
  acceptImprovement: async (improvementId) => {
    try {
      const response = await api.post('/api/resume/accept', { id: improvementId });
      return response.data;
    } catch (error) {
      throw error.response?.data || error.message;
    }
  },

  // Reject improvement
  rejectImprovement: async (improvementId) => {
    try {
      const response = await api.post('/api/resume/reject', { id: improvementId });
      return response.data;
    } catch (error) {
      throw error.response?.data || error.message;
    }
  },

  // Save improved resume
  saveResume: async (improvements) => {
    try {
      const response = await api.post('/api/resume/save', { improvements });
      return response.data;
    } catch (error) {
      throw error.response?.data || error.message;
    }
  },
};

export const atsService = {
  // Analyze ATS Score
  analyzeATS: async (resumeFile) => {
    const formData = new FormData();
    formData.append('resume', resumeFile);
    
    try {
      const response = await api.post('/api/ats/analyze', formData);
      return response.data;
    } catch (error) {
      throw error.response?.data || error.message;
    }
  },

  // Save ATS report
  saveReport: async (report) => {
    try {
      const response = await api.post('/api/ats/save', report);
      return response.data;
    } catch (error) {
      throw error.response?.data || error.message;
    }
  },
};

export const interviewService = {
  // Generate interview questions
  generateQuestions: async (skills, experienceLevel, numQuestions = 5) => {
    try {
      const response = await api.post('/api/interview/generate', {
        skills,
        experienceLevel,
        numQuestions,
      });
      return response.data;
    } catch (error) {
      throw error.response?.data || error.message;
    }
  },

  // Generate questions by uploading resume file (FormData)
  generateQuestionsWithResume: async (resumeFile, roleSpecific = false, role = '', numQuestions = 5) => {
    const formData = new FormData();
    formData.append('resume', resumeFile);
    formData.append('roleSpecific', roleSpecific ? '1' : '0');
    formData.append('role', role || '');
    formData.append('numQuestions', String(numQuestions));

    try {
      const response = await api.post('/api/interview/generate', formData);
      return response.data;
    } catch (error) {
      throw error.response?.data || error.message;
    }
  },

  // Fetch suggested roles from resume without generating full interview
  getSuggestedRoles: async (resumeFile) => {
    const formData = new FormData();
    formData.append('resume', resumeFile);
    try {
      const response = await api.post('/api/resume/suggest_roles', formData);
      return response.data;
    } catch (error) {
      throw error.response?.data || error.message;
    }
  },
  // Submit answer
  submitAnswer: async (interviewId, questionId, answer) => {
    try {
      const response = await api.post('/api/interview/answer', {
        interviewId,
        questionId,
        answer,
      });
      return response.data;
    } catch (error) {
      throw error.response?.data || error.message;
    }
  },

  // Get interview report
  getReport: async (interviewId) => {
    try {
      const response = await api.get(`/api/interview/report/${interviewId}`);
      return response.data;
    } catch (error) {
      throw error.response?.data || error.message;
    }
  },
};

export default api;
