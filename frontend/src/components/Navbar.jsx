import React from 'react';
import { useAuth } from '../context/AuthContext';
import { LogOut, User, LogIn, UserPlus, Sparkles } from 'lucide-react';

export default function Navbar({ activeView, setActiveView }) {
  const { user, isAuthenticated, logout } = useAuth();

  return (
    <header className="navbar">
      <div className="navbar-container">
        {/* Brand Logo */}
        <div 
          className="navbar-brand" 
          onClick={() => setActiveView(isAuthenticated ? 'dashboard' : 'login')}
          role="button"
          tabIndex={0}
        >
          <div className="brand-icon">
            <Sparkles size={20} />
          </div>
          <span className="brand-title">Quiz<span>App</span></span>
        </div>

        {/* Navigation Actions */}
        <nav className="navbar-actions">
          {isAuthenticated ? (
            <div className="user-profile-menu">
              <div className="user-badge" title={user?.email || 'Logged In'}>
                <div className="user-avatar">
                  {user?.full_name ? user.full_name.charAt(0).toUpperCase() : <User size={16} />}
                </div>
                <div className="user-meta">
                  <span className="user-name">{user?.full_name || 'Quiz User'}</span>
                  <span className="user-email">{user?.email}</span>
                </div>
              </div>

              <button
                type="button"
                className="btn btn-outline-danger btn-sm logout-btn"
                onClick={logout}
                title="Sign out of your account"
              >
                <LogOut size={16} />
                <span>Logout</span>
              </button>
            </div>
          ) : (
            <div className="auth-nav-buttons">
              <button
                type="button"
                className={`btn btn-sm ${activeView === 'login' ? 'btn-primary' : 'btn-ghost'}`}
                onClick={() => setActiveView('login')}
              >
                <LogIn size={16} />
                <span>Sign In</span>
              </button>

              <button
                type="button"
                className={`btn btn-sm ${activeView === 'register' ? 'btn-primary' : 'btn-outline'}`}
                onClick={() => setActiveView('register')}
              >
                <UserPlus size={16} />
                <span>Register</span>
              </button>
            </div>
          )}
        </nav>
      </div>
    </header>
  );
}
