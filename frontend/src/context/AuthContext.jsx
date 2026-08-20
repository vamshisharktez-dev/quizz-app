/**
 * AuthContext.jsx - Global React Authentication State Manager.
 * Handles user session persistence in localStorage, automatic token validation on refresh,
 * login, registration, and logout operations.
 */

import React, { createContext, useContext, useState, useEffect } from 'react';
import { loginUser, registerUser, fetchCurrentUser, logoutUser } from '../services/api';

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [token, setToken] = useState(() => localStorage.getItem('quiz_auth_token'));
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState(null);

  // Check token on initial app load & page refreshes
  useEffect(() => {
    async function validateStoredSession() {
      const storedToken = localStorage.getItem('quiz_auth_token');
      if (!storedToken) {
        setIsLoading(false);
        return;
      }

      try {
        const userProfile = await fetchCurrentUser();
        setUser(userProfile);
        setToken(storedToken);
      } catch (err) {
        console.warn('Stored session invalid or expired:', err.message);
        // Clear invalid credentials
        localStorage.removeItem('quiz_auth_token');
        setToken(null);
        setUser(null);
      } finally {
        setIsLoading(false);
      }
    }

    validateStoredSession();
  }, []);

  const login = async (email, password) => {
    setIsLoading(true);
    setError(null);
    try {
      const res = await loginUser({ email, password });
      if (res.access_token) {
        localStorage.setItem('quiz_auth_token', res.access_token);
        setToken(res.access_token);
        setUser(res.user);
      }
      return { success: true, user: res.user, message: res.message };
    } catch (err) {
      setError(err.message);
      return { success: false, error: err.message };
    } finally {
      setIsLoading(false);
    }
  };

  const register = async (name, email, password, confirmPassword) => {
    setIsLoading(true);
    setError(null);
    try {
      const res = await registerUser({ name, email, password, confirmPassword });
      // If Supabase provides immediate session (email confirmation turned off)
      if (res.access_token && res.user) {
        localStorage.setItem('quiz_auth_token', res.access_token);
        setToken(res.access_token);
        setUser(res.user);
      }
      return {
        success: true,
        message: res.message,
        requiresEmailConfirmation: res.requires_email_confirmation,
        user: res.user,
      };
    } catch (err) {
      setError(err.message);
      return { success: false, error: err.message };
    } finally {
      setIsLoading(false);
    }
  };

  const logout = async () => {
    try {
      await logoutUser();
    } catch (err) {
      console.warn('Logout API warning:', err.message);
    } finally {
      localStorage.removeItem('quiz_auth_token');
      setToken(null);
      setUser(null);
      setError(null);
    }
  };

  const clearError = () => setError(null);

  const value = {
    user,
    token,
    isAuthenticated: !!user,
    isLoading,
    error,
    login,
    register,
    logout,
    clearError,
  };

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
}
