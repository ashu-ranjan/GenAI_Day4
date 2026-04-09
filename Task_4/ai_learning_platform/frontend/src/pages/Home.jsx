import React from 'react';
import { motion } from 'framer-motion';
import { ArrowRight, BookOpen, MessageCircle, BarChart3 } from 'lucide-react';
import { Link } from 'react-router-dom';

const Feature = ({ icon: Icon, title, desc }) => (
  <div className="glass" style={{ padding: '1.5rem', flex: 1, minWidth: '250px' }}>
    <div style={{ color: 'var(--primary)', marginBottom: '1rem' }}><Icon size={32} /></div>
    <h3 style={{ marginBottom: '0.5rem' }}>{title}</h3>
    <p style={{ color: 'var(--text-muted)', fontSize: '0.9rem' }}>{desc}</p>
  </div>
);

const Home = () => {
  return (
    <div style={{ textAlign: 'center', padding: '100px 20px' }}>
      <motion.h1 
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        style={{ fontSize: '4rem', marginBottom: '1.5rem', maxWidth: '800px', margin: '0 auto 1.5rem' }}
      >
        Unlock Your Potential with <span style={{ color: 'var(--primary)', background: 'linear-gradient(to right, var(--primary), var(--secondary))', WebkitBackgroundClip: 'text', WebkitTextFillColor: 'transparent' }}>AI-Powered Learning</span>
      </motion.h1>
      <motion.p 
        initial={{ opacity: 0 }} 
        animate={{ opacity: 1 }}
        transition={{ delay: 0.2 }}
        style={{ fontSize: '1.25rem', color: 'var(--text-muted)', marginBottom: '3rem', maxWidth: '600px', margin: '0 auto 3rem' }}
      >
        Personalized courses and an intelligent tutor available 24/7 to guide you through your learning journey.
      </motion.p>
      
      <div style={{ display: 'flex', gap: '1rem', justifyContent: 'center', marginBottom: '5rem' }}>
        <Link to="/courses" className="btn btn-primary" style={{ fontSize: '1.1rem', padding: '1rem 2rem' }}>
          Explore Courses <ArrowRight size={20} />
        </Link>
        <Link to="/chatbot" className="btn glass" style={{ fontSize: '1.1rem', padding: '1rem 2rem' }}>
          Try Tutor AI
        </Link>
      </div>

      <div style={{ display: 'flex', gap: '2rem', flexWrap: 'wrap', marginTop: '4rem' }}>
        <Feature 
          icon={BookOpen} 
          title="Personalized Courses" 
          desc="Curated content tailored to your learning pace and interests." 
        />
        <Feature 
          icon={MessageCircle} 
          title="Interactive Tutor" 
          desc="Real-time AI tutor to answer all your course-related questions." 
        />
        <Feature 
          icon={BarChart3} 
          title="Progress Tracking" 
          desc="Monitor your growth with our advanced analytics dashboard." 
        />
      </div>
    </div>
  );
};

export default Home;
