import React from 'react';
import { useAuth } from '../context/AuthContext';
import { User, ShieldCheck, Mail, Calendar, KeyRound, Sparkles, BookOpen, Trophy } from 'lucide-react';

export default function Dashboard() {
  const { user } = useAuth();

  const formattedDate = user?.created_at
    ? new Date(user.created_at).toLocaleDateString(undefined, {
        year: 'numeric',
        month: 'short',
        day: 'numeric',
      })
    : 'Active Member';

  return (
    <div className="dashboard-container">
      {/* Welcome Header */}
      <section className="dashboard-hero">
        <div className="hero-content">
          <div className="hero-badge">
            <ShieldCheck size={16} />
            <span>Authenticated via Supabase Auth</span>
          </div>
          <h1>Welcome, <span className="highlight-text">{user?.full_name || 'Quiz Player'}</span>!</h1>
          <p>Your authentication session is active and secure. You have access to your personal quiz profile.</p>
        </div>
      </section>

      {/* Profile & Session Details Grid */}
      <div className="dashboard-grid">
        {/* User Profile Card */}
        <div className="dashboard-card profile-card">
          <div className="card-header">
            <div className="card-icon">
              <User size={20} />
            </div>
            <h3>User Profile</h3>
          </div>
          <div className="card-body">
            <div className="profile-detail-row">
              <span className="detail-label"><User size={15} /> Full Name</span>
              <span className="detail-value">{user?.full_name || 'Not provided'}</span>
            </div>

            <div className="profile-detail-row">
              <span className="detail-label"><Mail size={15} /> Email</span>
              <span className="detail-value">{user?.email}</span>
            </div>

            <div className="profile-detail-row">
              <span className="detail-label"><KeyRound size={15} /> User ID</span>
              <span className="detail-value mono-text" title={user?.id}>
                {user?.id ? `${user.id.slice(0, 12)}...` : 'Unknown'}
              </span>
            </div>

            <div className="profile-detail-row">
              <span className="detail-label"><Calendar size={15} /> Member Since</span>
              <span className="detail-value">{formattedDate}</span>
            </div>
          </div>
        </div>

        {/* Security & Token Status Card */}
        <div className="dashboard-card status-card">
          <div className="card-header">
            <div className="card-icon success-icon">
              <ShieldCheck size={20} />
            </div>
            <h3>Session Status</h3>
          </div>
          <div className="card-body">
            <div className="status-indicator-box">
              <div className="status-pill active">
                <span className="status-dot" />
                <span>JWT Session Valid</span>
              </div>
              <p className="status-desc">
                Protected API calls automatically send your Bearer token to FastAPI endpoints for verified access.
              </p>
            </div>

            <div className="role-tag">
              Role: <strong>{user?.role || 'authenticated'}</strong>
            </div>
          </div>
        </div>
      </div>

      {/* Next Step / Module 4 Preview */}
      <section className="next-module-banner">
        <div className="module-banner-icon">
          <Sparkles size={28} />
        </div>
        <div className="module-banner-text">
          <h4>Module 3 (User Authentication) is Fully Operational</h4>
          <p>
            You are successfully logged in. In <strong>Module 4</strong>, this dashboard will feature quiz category discovery, real-time timer countdowns, interactive question answering, and score leaderboards.
          </p>
        </div>
      </section>
    </div>
  );
}
