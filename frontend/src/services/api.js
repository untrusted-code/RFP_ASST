import axios from 'axios';

const API_BASE_URL = 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// ============================================================================
// RFP API Calls
// ============================================================================

export const rfpAPI = {
  // List all RFPs
  list: async (params = {}) => {
    const response = await api.get('/api/rfp/', { params });
    return response.data;
  },

  // Get RFP details with questions
  get: async (rfpId) => {
    const response = await api.get(`/api/rfp/${rfpId}`);
    return response.data;
  },

  // Get questions for an RFP
  getQuestions: async (rfpId) => {
    const response = await api.get(`/api/rfp/${rfpId}/questions`);
    return response.data;
  },

  // Upload RFP file
  upload: async (file) => {
    const formData = new FormData();
    formData.append('file', file);
    const response = await api.post('/api/rfp/upload', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return response.data;
  },

  // Process RFP (extract questions and match)
  process: async (rfpId, llmProvider = 'openai', llmModel = null) => {
    const response = await api.post(`/api/rfp/${rfpId}/process`, {
      llm_provider: llmProvider,
      llm_model: llmModel,
    });
    return response.data;
  },

  // Update a question's answer
  updateQuestion: async (rfpId, questionId, updates) => {
    const response = await api.put(`/api/rfp/${rfpId}/questions/${questionId}`, updates);
    return response.data;
  },

  // Update RFP status
  updateStatus: async (rfpId, status) => {
    const response = await api.put(`/api/rfp/${rfpId}/status`, { status });
    return response.data;
  },

  // Delete RFP
  delete: async (rfpId) => {
    const response = await api.delete(`/api/rfp/${rfpId}`);
    return response.data;
  },

  // Export RFP
  export: async (rfpId, format = 'docx') => {
    const response = await api.post(`/api/rfp/${rfpId}/export`, {
      format,
    });
    return response.data;
  },
};

// ============================================================================
// Q&A Library API Calls
// ============================================================================

export const qaAPI = {
  // List all Q&A entries
  list: async (params = {}) => {
    const response = await api.get('/api/qa-library/', { params });
    return response.data;
  },

  // Get single Q&A entry
  get: async (qaId) => {
    const response = await api.get(`/api/qa-library/${qaId}`);
    return response.data;
  },

  // Upload Q&A library CSV
  uploadCSV: async (file, replaceExisting = true) => {
    const formData = new FormData();
    formData.append('file', file);
    const response = await api.post(
      `/api/qa-library/upload?replace_existing=${replaceExisting}`,
      formData,
      {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      }
    );
    return response.data;
  },

  // Get Q&A statistics
  getStats: async () => {
    const response = await api.get('/api/qa-library/stats/summary');
    return response.data;
  },

  // Delete Q&A entry
  delete: async (qaId) => {
    const response = await api.delete(`/api/qa-library/${qaId}`);
    return response.data;
  },
};

// ============================================================================
// Health Check
// ============================================================================

export const healthAPI = {
  check: async () => {
    const response = await api.get('/health');
    return response.data;
  },
};

export default api;
