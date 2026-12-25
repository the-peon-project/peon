import axios from 'axios';

// Resolve the backend origin. REACT_APP_BACKEND_URL is authoritative when
// set; otherwise fall back to the page origin (same-container production
// deployments serve web+api from one origin) or the local dev backend.
// The old code produced "undefined/api" whenever the env var was unset.
function resolveBackendUrl() {
  if (process.env.REACT_APP_BACKEND_URL) {
    return process.env.REACT_APP_BACKEND_URL.replace(/\/$/, '');
  }
  if (typeof window !== 'undefined') {
    const { origin, port } = window.location;
    // CRA dev server on :3000 talks to the dev backend on :8001.
    if (port === '3000') {
      return 'http://localhost:8001';
    }
    return origin;
  }
  return 'http://localhost:8001';
}

const BACKEND_URL = resolveBackendUrl();
export const API_BASE = `${BACKEND_URL}/api`;

// Create axios instance with auth interceptor
export const api = axios.create({
  baseURL: API_BASE,
});

// Add auth token to requests
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Handle 401 responses
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('token');
      localStorage.removeItem('user');
      window.location.reload();
    }
    return Promise.reject(error);
  }
);

export { BACKEND_URL };
