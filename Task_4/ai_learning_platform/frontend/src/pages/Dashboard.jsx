import React from 'react';
import { motion } from 'framer-motion';
import { BookOpen, Award, Clock, Star, Zap } from 'lucide-react';

const StatCard = ({ icon: Icon, title, value, color }) => (
  <div className="glass" style={{ padding: '1.5rem', flex: 1, minWidth: '200px', display: 'flex', alignItems: 'center', gap: '1rem' }}>
    <div style={{ background: color, padding: '0.75rem', borderRadius: '0.75rem' }}><Icon size={24} color="white" /></div>
    <div>
      <h4 style={{ color: 'var(--text-muted)', fontSize: '0.85rem' }}>{title}</h4>
      <p style={{ fontSize: '1.5rem', fontWeight: 700 }}>{value}</p>
    </div>
  </div>
);

const CourseProgress = ({ title, progress }) => (
  <div className="glass" style={{ padding: '1.5rem', marginBottom: '1rem' }}>
    <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '0.5rem' }}>
      <span style={{ fontWeight: 600 }}>{title}</span>
      <span style={{ color: 'var(--primary)' }}>{progress}%</span>
    </div>
    <div style={{ height: '8px', background: 'var(--border)', borderRadius: '4px', overflow: 'hidden' }}>
      <motion.div 
        initial={{ width: 0 }} 
        animate={{ width: `${progress}%` }}
        transition={{ duration: 1 }}
        style={{ height: '100%', background: 'linear-gradient(to right, var(--primary), var(--secondary))' }} 
      />
    </div>
  </div>
);

const Dashboard = () => {
  return (
    <div style={{ padding: '40px 0' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-end', marginBottom: '3rem' }}>
        <div>
          <h2 style={{ fontSize: '2.5rem' }}>Dashboard</h2>
          <p style={{ color: 'var(--text-muted)' }}>Welcome back, Student!</p>
        </div>
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', color: 'var(--accent)', fontWeight: 600 }}>
          <Zap size={20} fill="currentColor" /> 7 Day Streak
        </div>
      </div>

      <div style={{ display: 'flex', gap: '2rem', flexWrap: 'wrap', marginBottom: '3rem' }}>
        <StatCard icon={BookOpen} title="Courses Started" value="3" color="#6366f1" />
        <StatCard icon={Award} title="Certificates" value="1" color="#a855f7" />
        <StatCard icon={Clock} title="Learning Hours" value="12.4" color="#22d3ee" />
        <StatCard icon={Star} title="Average Score" value="94%" color="#f59e0b" />
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '2rem', flexWrap: 'wrap' }}>
        <div style={{ textAlign: 'left' }}>
          <h3 style={{ marginBottom: '1.5rem' }}>Course Progress</h3>
          <CourseProgress title="Mastering LLMs with LangChain" progress={75} />
          <CourseProgress title="Full-Stack React & FastAPI" progress={20} />
          <CourseProgress title="Advanced LangGraph Architectures" progress={45} />
        </div>
        <div className="glass" style={{ padding: '1.5rem', textAlign: 'left' }}>
          <h3 style={{ marginBottom: '1.5rem' }}>Recommended for you</h3>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
            {['Building Vector Databases', 'FastAPI Best Practices', 'React for AI Specialists'].map((rec, i) => (
              <div key={i} className="glass" style={{ padding: '1rem', border: '1px solid var(--border)', cursor: 'pointer', transition: 'all 0.2s' }}>
                <div style={{ fontWeight: 600, color: 'white' }}>{rec}</div>
                <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>Course • 4.5 hours</p>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
};

export default Dashboard;
