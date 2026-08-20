/**
 * App.jsx - Main Application View Router for Quiz App.
 * Implements route protection and state management for Module 3 Authentication.
 */

import React, { useState, useEffect } from 'react';
import { AuthProvider, useAuth } from './context/AuthContext';
import Navbar from './components/Navbar';
import Login from './components/Login';
import Register from './components/Register';
import Dashboard from './components/Dashboard';
import './App.css';

function MainLayout() {
  const { isAuthenticated, isLoading } = useAuth();
  const [activeView, setActiveView] = useState('login');
  const [infoMessage, setInfoMessage] = useState('');

  // Synchronize activeView with authentication state
  useEffect(() => {
    if (!isLoading) {
      if (isAuthenticated) {
        setActiveView('dashboard');
      } else {
        // If logged out and on dashboard, switch to login
        setActiveView((prev) => (prev === 'dashboard' ? 'login' : prev));
      }
    }
  }, [isAuthenticated, isLoading]);

  // Loading Screen while session token is being verified with Supabase
  if (isLoading) {
    return (
      <div className="loading-screen">
        <div className="spinner-large" />
        <p>Verifying secure session with Supabase...</p>
      </div>
    );
  }

  return (
    <div className="app-layout">
      {/* Top Navigation */}
      <Navbar activeView={activeView} setActiveView={setActiveView} />

      {/* Main Viewport */}
      <main className="main-content-viewport">
        {/* Unauthenticated Views */}
        {!isAuthenticated && activeView === 'login' && (
          <Login
            setActiveView={setActiveView}
            infoMessage={infoMessage}
            setInfoMessage={setInfoMessage}
          />
        )}

        {!isAuthenticated && activeView === 'register' && (
          <Register
            setActiveView={setActiveView}
            setInfoMessage={setInfoMessage}
          />
        )}

        {/* Authenticated Dashboard View (Protected) */}
        {isAuthenticated && (
          <Dashboard />
        )}
      </main>
    </div>
  );
}

export default function App() {
  return (
    <AuthProvider>
      <MainLayout />
    </AuthProvider>
  );
}
