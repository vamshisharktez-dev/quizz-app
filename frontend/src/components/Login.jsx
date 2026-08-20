import React, { useState } from 'react';
import { useAuth } from '../context/AuthContext';
import { Mail, Lock, Eye, EyeOff, LogIn, AlertCircle, CheckCircle2 } from 'lucide-react';

export default function Login({ setActiveView, infoMessage, setInfoMessage }) {
  const { login, isLoading, error, clearError } = useAuth();

  const [formData, setFormData] = useState({
    email: '',
    password: '',
  });

  const [showPassword, setShowPassword] = useState(false);
  const [formValidation, setFormValidation] = useState('');

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData((prev) => ({ ...prev, [name]: value }));
    if (formValidation) setFormValidation('');
    if (error) clearError();
    if (infoMessage) setInfoMessage('');
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setFormValidation('');

    const email = formData.email.trim();
    const password = formData.password;

    if (!email || !password) {
      setFormValidation('Please enter both your email address and password.');
      return;
    }

    const res = await login(email, password);
    if (res.success) {
      setActiveView('dashboard');
    }
  };

  return (
    <div className="auth-card-wrapper">
      <div className="auth-card">
        <div className="auth-header">
          <div className="auth-badge">
            <LogIn size={24} />
          </div>
          <h2>Welcome Back</h2>
          <p>Sign in to your Quiz App account to continue</p>
        </div>

        {/* Global Info / Success Banner (e.g. from registration) */}
        {infoMessage && (
          <div className="alert-banner alert-success">
            <CheckCircle2 size={18} />
            <span>{infoMessage}</span>
          </div>
        )}

        {/* Error Banner */}
        {(error || formValidation) && (
          <div className="alert-banner alert-danger">
            <AlertCircle size={18} />
            <span>{formValidation || error}</span>
          </div>
        )}

        <form onSubmit={handleSubmit} className="auth-form">
          {/* Email Field */}
          <div className="form-group">
            <label htmlFor="login-email">Email Address</label>
            <div className="input-icon-wrapper">
              <Mail className="input-icon" size={18} />
              <input
                id="login-email"
                type="email"
                name="email"
                placeholder="name@example.com"
                value={formData.email}
                onChange={handleChange}
                disabled={isLoading}
                required
                autoComplete="email"
              />
            </div>
          </div>

          {/* Password Field */}
          <div className="form-group">
            <label htmlFor="login-password">Password</label>
            <div className="input-icon-wrapper">
              <Lock className="input-icon" size={18} />
              <input
                id="login-password"
                type={showPassword ? 'text' : 'password'}
                name="password"
                placeholder="Enter your password"
                value={formData.password}
                onChange={handleChange}
                disabled={isLoading}
                required
                autoComplete="current-password"
              />
              <button
                type="button"
                className="password-toggle"
                onClick={() => setShowPassword(!showPassword)}
                tabIndex={-1}
                title={showPassword ? 'Hide password' : 'Show password'}
              >
                {showPassword ? <EyeOff size={18} /> : <Eye size={18} />}
              </button>
            </div>
          </div>

          {/* Submit Button */}
          <button
            type="submit"
            className="btn btn-primary btn-block btn-lg"
            disabled={isLoading}
          >
            {isLoading ? (
              <span className="spinner-text">
                <span className="spinner" />
                Signing In...
              </span>
            ) : (
              <>
                <LogIn size={18} />
                <span>Sign In</span>
              </>
            )}
          </button>
        </form>

        {/* Card Footer Switcher */}
        <div className="auth-footer">
          <span>Don't have an account yet?</span>
          <button
            type="button"
            className="btn-link"
            onClick={() => {
              clearError();
              if (infoMessage) setInfoMessage('');
              setActiveView('register');
            }}
          >
            Create an Account
          </button>
        </div>
      </div>
    </div>
  );
}
