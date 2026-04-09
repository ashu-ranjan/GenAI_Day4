import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { Book, User, BarChart, Clock, Star, ArrowRight } from 'lucide-react';

const CourseCard = ({ course }) => (
  <div className="glass card" style={{ padding: '1.5rem', textAlign: 'left', display: 'flex', flexDirection: 'column', gap: '0.75rem', position: 'relative', overflow: 'hidden' }}>
    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.5rem' }}>
      <div style={{ display: 'flex', gap: '0.5rem' }}>
        <span style={{ fontSize: '0.7rem', fontWeight: 800, padding: '0.2rem 0.5rem', background: 'var(--primary-glow)', color: 'white', borderRadius: '0.5rem', textTransform: 'uppercase' }}>
          {course.level}
        </span>
        <span style={{ fontSize: '0.7rem', fontWeight: 800, padding: '0.2rem 0.5rem', background: 'rgba(34, 211, 238, 0.2)', color: 'var(--accent)', borderRadius: '0.5rem', display: 'flex', alignItems: 'center', gap: '0.25rem' }}>
          <Star size={12} fill="currentColor" /> {course.rating}
        </span>
      </div>
      <Book size={20} color="var(--primary)" />
    </div>
    
    <h3 style={{ fontSize: '1.4rem', fontWeight: 800, lineHeight: '1.2' }}>{course.title}</h3>
    <p style={{ color: 'var(--text-muted)', fontSize: '0.9rem', flex: 1, margin: '0.5rem 0' }}>{course.description}</p>
    
    <div style={{ display: 'flex', alignItems: 'center', gap: '1rem', color: 'var(--text-muted)', fontSize: '0.8rem', marginBottom: '1rem' }}>
      <div style={{ display: 'flex', alignItems: 'center', gap: '0.25rem' }}>
        <Clock size={16} /> {course.duration}
      </div>
      <div style={{ display: 'flex', alignItems: 'center', gap: '0.25rem' }}>
        <User size={16} /> {course.instructor}
      </div>
    </div>

    <button className="btn btn-primary" style={{ width: '100%', justifyContent: 'center', fontSize: '0.9rem' }}>
      Enroll Now <ArrowRight size={16} />
    </button>
  </div>
);

const Courses = () => {
  const [courses, setCourses] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    // Replace with your FastAPI backend URL if different
    axios.get('http://localhost:8000/courses')
      .then(res => {
        setCourses(res.data);
        setLoading(false);
      })
      .catch(err => {
        console.error(err);
        setLoading(false);
      });
  }, []);

  return (
    <div style={{ padding: '40px 0' }}>
      <h2 style={{ fontSize: '2.5rem', marginBottom: '1rem', textAlign: 'left' }}>Our Courses</h2>
      <p style={{ color: 'var(--text-muted)', marginBottom: '3rem', textAlign: 'left', maxWidth: '600px' }}>
        Explore our curated selection of AI and development courses designed to take you from beginner to expert.
      </p>
      
      {loading ? (
        <div style={{ textAlign: 'center', padding: '3rem' }}>Loading courses...</div>
      ) : (
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(300px, 1fr))', gap: '2rem' }}>
          {courses.map(course => (
            <CourseCard key={course.id} course={course} />
          ))}
        </div>
      )}
    </div>
  );
};

export default Courses;
