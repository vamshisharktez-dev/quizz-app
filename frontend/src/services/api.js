/**
 * api.js - Centralized API Service for Quiz App Frontend.
 * Communicates strictly with the FastAPI backend.
 * Uses environment variable VITE_API_BASE_URL or falls back to http://127.0.0.1:8000.
 */

const BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000';
const API_URL = `${BASE_URL}/api`;

/**
 * Helper to make HTTP requests with automatic JSON handling and Bearer token injection.
 */
async function request(endpoint, options = {}) {
  const url = `${API_URL}${endpoint}`;

  const token = localStorage.getItem('quiz_auth_token');
  const headers = {
    'Content-Type': 'application/json',
    ...(token ? { Authorization: `Bearer ${token}` } : {}),
    ...options.headers,
  };

  try {
    const response = await fetch(url, {
      ...options,
      headers,
    });

    const data = await response.json().catch(() => null);

    if (!response.ok) {
      let errorMessage = 'An unexpected error occurred.';
      if (data && data.detail) {
        if (typeof data.detail === 'string') {
          errorMessage = data.detail;
        } else if (Array.isArray(data.detail)) {
          // FastAPI / Pydantic validation error list
          errorMessage = data.detail.map((err) => err.msg || err.message).join(', ');
        }
      } else if (data && data.message) {
        errorMessage = data.message;
      } else {
        errorMessage = `Server Error (${response.status}): ${response.statusText}`;
      }
      throw new Error(errorMessage);
    }

    return data;
  } catch (error) {
    console.error(`[API Error] ${options.method || 'GET'} ${endpoint}:`, error.message);
    throw error;
  }
}

// ==========================================
// Authentication API Endpoints (Module 3)
// ==========================================

export async function registerUser({ name, email, password, confirmPassword }) {
  return request('/auth/register', {
    method: 'POST',
    body: JSON.stringify({
      name,
      email,
      password,
      confirm_password: confirmPassword,
    }),
  });
}

export async function loginUser({ email, password }) {
  return request('/auth/login', {
    method: 'POST',
    body: JSON.stringify({
      email,
      password,
    }),
  });
}

export async function fetchCurrentUser() {
  return request('/auth/me', {
    method: 'GET',
  });
}

export async function logoutUser() {
  return request('/auth/logout', {
    method: 'POST',
  });
}

export async function checkBackendHealth() {
  return request('/health', {
    method: 'GET',
  });
}
