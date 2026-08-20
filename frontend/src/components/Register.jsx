import React, { useState } from 'react';
import { useAuth } from '../context/AuthContext';
import { User, Mail, Lock, Eye, EyeOff, UserPlus, AlertCircle, CheckCircle2, ShieldCheck } from 'lucide-react';

export default function Register({ setActiveView, setInfoMessage }) {
  const { register, isLoading, error, clearError } = useAuth();

  const [formData, setFormData] = useState({
    name: '',
    email: '',
    password: '',
    confirmPassword: '',
  });

  const [showPassword, setShowPassword] = useState(false);
  const [showConfirmPassword, setShowConfirmPassword] = useState(false);
  const [formValidation, setFormValidation] = useState('');
  const [successNotice, setSuccessNotice] = useState('');

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData((prev) => ({ ...prev, [name]: value }));
    if (formValidation) setFormValidation('');
    if (error) clearError();
  };

  const isPasswordValid = formData.password.length >= 6;
  const doPasswordsMatch = formData.password && formData.password === formData.confirmPassword;

  const handleSubmit = async (e) => {
    e.preventDefault();
    setFormValidation('');
    setSuccessNotice('');

    const name = formData.name.trim();
    const email = formData.email.trim();
    const password = formData.password;
    const confirmPassword = formData.confirmPassword;

    if (!name || !email || !password || !confirmPassword) {
      setFormValidation('Please fill in all required fields.');
      return;
    }

    if (name.length < 2) {
      setFormValidation('Full name must be at least 2 characters.');
      return;
    }

    if (password.length < 6) {
      setFormValidation('Password must be at least 6 characters long.');
      return;
    }

    if (password !== confirmPassword) {
      setFormValidation('Passwords do not match.');
      return;
    }

    const res = await register(name, email, password, confirmPassword);
    if (res.success) {
      if (res.requiresEmailConfirmation) {
        setSuccessNotice(
          res.message || 'Account created successfully! Please check your email to confirm your account, then sign in.'
        );
      } else {
        // If immediate session is given, redirect directly to dashboard
        setActiveView('dashboard');
      }
    }
  };

  return (
    <div className="auth-card-wrapper">
      <div className="auth-card">
        <div className="auth-header">
          <div className="auth-badge">
            <UserPlus size={24} />
          </div>
          <h2>Create Account</h2>
          <p>Join Quiz App to test your knowledge and track your scores</p>
        </div>

        {/* Success / Email Verification Banner */}
        {successNotice && (
          <div className="alert-banner alert-success">
            <CheckCircle2 size={20} />
            <div>
              <p style={{ margin: 0, fontWeight: 600 }}>Account Registered!</p>
              <p style={{ margin: '0.25rem 0 0 0', fontSize: '0.85rem' }}>{successNotice}</p>
              <button
                type="button"
                className="btn btn-primary btn-sm"
                style={{ marginTop: '0.75rem' }}
                onClick={() => {
                  setInfoMessage('Account created. You can now sign in!');
                  setActiveView('login');
                }}
              >
                Proceed to Sign In
              </button>
            </div>
          </div>
        )}

        {/* Error Banner */}
        {(error || formValidation) && (
          <div className="alert-banner alert-danger">
            <AlertCircle size={18} />
            <span>{formValidation || error}</span>
          </div>
        )}

        {!successNotice && (
          <form onSubmit={handleSubmit} className="auth-form">
            {/* Full Name */}
            <div className="form-group">
              <label htmlFor="register-name">Full Name</label>
              <div className="input-icon-wrapper">
                <User className="input-icon" size={18} />
                <input
                  id="register-name"
                  type="text"
                  name="name"
                  placeholder="e.g. Alex Johnson"
                  value={formData.name}
                  onChange={handleChange}
                  disabled={isLoading}
                  required
                  autoComplete="name"
                />
              </div>
            </div>

            {/* Email Field */}
            <div className="form-group">
              <label htmlFor="register-email">Email Address</label>
              <div className="input-icon-wrapper">
                <Mail className="input-icon" size={18} />
                <input
                  id="register-email"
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
              <label htmlFor="register-password">Password</label>
              <div className="input-icon-wrapper">
                <Lock className="input-icon" size={18} />
                <input
                  id="register-password"
                  type={showPassword ? 'text' : 'password'}
                  name="password"
                  placeholder="At least 6 characters"
                  value={formData.password}
                  onChange={handleChange}
                  disabled={isLoading}
                  required
                  autoComplete="new-password"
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

            {/* Confirm Password Field */}
            <div className="form-group">
              <label htmlFor="register-confirm-password">Confirm Password</label>
              <div className="input-icon-wrapper">
                <Lock className="input-icon" size={18} />
                <input
                  id="register-confirm-password"
                  type={showConfirmPassword ? 'text' : 'password'}
                  name="confirmPassword"
                  placeholder="Re-enter your password"
                  value={formData.confirmPassword}
                  onChange={handleChange}
                  disabled={isLoading}
                  required
                  autoComplete="new-password"
                />
                <button
                  type="button"
                  className="password-toggle"
                  onClick={() => setShowConfirmPassword(!showConfirmPassword)}
                  tabIndex={-1}
                  title={showConfirmPassword ? 'Hide password' : 'Show password'}
                >
                  {showConfirmPassword ? <EyeOff size={18} /> : <Eye size={18} />}
                </button>
              </div>
            </div>

            {/* Password Validation Hints */}
            <div className="password-hints">
              <div className={`hint-item ${isPasswordValid ? 'valid' : ''}`}>
                <ShieldCheck size={14} />
                <span>At least 6 characters</span>
              </div>
              <div className={`hint-item ${formData.confirmPassword && doPasswordsMatch ? 'valid' : ''}`}>
                <ShieldCheck size={14} />
                <span>Passwords match</span>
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
                  Creating Account...
                </span>
              ) : (
                <>
                  <UserPlus size={18} />
                  <span>Create Account</span>
                </>
              )}
            </button>
          </form>
        )}

        {/* Card Footer Switcher */}
        <div className="auth-footer">
          <span>Already have an account?</span>
          <button
            type="button"
            className="btn-link"
            onClick={() => {
              clearError();
              setActiveView('login');
            }}
          >
            Sign In Here
          </button>
        </div>
      </div>
    </div>
  );
}
