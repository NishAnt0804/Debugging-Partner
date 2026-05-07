import axios from 'axios';

const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000/api';

const api = axios.create({
  baseURL: API_BASE,
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
});

/**
 * Submit code for AI debugging analysis.
 * @param {string} code - The source code to analyze
 * @param {string} errorMessage - Optional runtime error message
 * @param {string} language - Programming language
 * @param {string} analysisMode - 'runtime', 'static', or 'full'
 */
export const debugCode = async (code, errorMessage, language, analysisMode = 'full') => {
  const response = await api.post('/debug', {
    code,
    error_message: errorMessage || '',
    language,
    analysis_mode: analysisMode,
  });
  return response.data;
};

/**
 * Retrieve debugging session history.
 */
export const getHistory = async (limit = 20, skip = 0) => {
  const response = await api.get('/history', {
    params: { limit, skip },
  });
  return response.data;
};

/**
 * Retrieve a specific debugging session by ID.
 */
export const getSession = async (sessionId) => {
  const response = await api.get(`/history/${sessionId}`);
  return response.data;
};

/**
 * Delete a debugging session.
 */
export const deleteSession = async (sessionId) => {
  await api.delete(`/history/${sessionId}`);
};

/**
 * Health check.
 */
export const checkHealth = async () => {
  const response = await api.get('/health');
  return response.data;
};

export default api;
