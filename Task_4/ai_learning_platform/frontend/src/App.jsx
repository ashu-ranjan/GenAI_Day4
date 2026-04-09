import React from 'react';
import { BrowserRouter as Router, Routes, Route, NavLink } from 'react-router-dom';
import { LayoutGrid, GraduationCap, MessageSquare, LayoutDashboard, Zap } from 'lucide-react';

// Lazy load pages
const Home = React.lazy(() => import('./pages/Home'));
const Courses = React.lazy(() => import('./pages/Courses'));
const Chatbot = React.lazy(() => import('./pages/Chatbot'));
const Dashboard = React.lazy(() => import('./pages/Dashboard'));

const Navigation = () => (
  <nav className="glass" style={{ margin: '1rem', padding: '1rem', display: 'flex', justifyContent: 'space-between', alignItems: 'center', position: 'sticky', top: '1rem', zIndex: 100 }}>
    <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', fontWeight: 800, fontSize: '1.25rem', color: 'var(--primary)', fontFamily: 'Outfit' }}>
      <Zap size={24} fill="currentColor" />
      <span>NexusAI</span>
    </div>
    <div style={{ display: 'flex', gap: '2rem' }}>
      <NavLink to="/" className={({ isActive }) => `nav-link ${isActive ? 'active' : ''}`}>
        <LayoutGrid size={20} /> Home
      </NavLink>
      <NavLink to="/courses" className={({ isActive }) => `nav-link ${isActive ? 'active' : ''}`}>
        <GraduationCap size={20} /> Courses
      </NavLink>
      <NavLink to="/chatbot" className={({ isActive }) => `nav-link ${isActive ? 'active' : ''}`}>
        <MessageSquare size={20} /> Tutor AI
      </NavLink>
      <NavLink to="/dashboard" className={({ isActive }) => `nav-link ${isActive ? 'active' : ''}`}>
        <LayoutDashboard size={20} /> Dashboard
      </NavLink>
    </div>
    <button className="btn btn-primary" style={{ padding: '0.5rem 1rem' }}>Get Started</button>
  </nav>
);

function App() {
  return (
    <Router>
      <Navigation />
      <main style={{ padding: '1rem', maxWidth: '1200px', margin: '0 auto' }}>
        <React.Suspense fallback={<div style={{ padding: '2rem', textAlign: 'center' }}>Loading...</div>}>
          <Routes>
            <Route path="/" element={<Home />} />
            <Route path="/courses" element={<Courses />} />
            <Route path="/chatbot" element={<Chatbot />} />
            <Route path="/dashboard" element={<Dashboard />} />
          </Routes>
        </React.Suspense>
      </main>
    </Router>
  );
}

export default App;
