import React from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import { useAuth } from './AuthContext';
import Navbar from './components/Navbar';
import Login from './pages/Login';
import AdminDashboard from './pages/AdminDashboard';
import DoctorDashboard from './pages/DoctorDashboard';
import PatientDashboard from './pages/PatientDashboard';

function PrivateRoute({ children, roles }) {
  const { user, loading } = useAuth();
  if (loading) return <div style={{ padding: '3rem', textAlign: 'center' }}>Loading…</div>;
  if (!user) return <Navigate to="/login" replace />;
  if (roles && !roles.includes(user.role)) return <Navigate to="/login" replace />;
  return children;
}

function AppRoutes() {
  return (
    <Router>
      <Navbar />
      <main className="main-content">
        <Routes>
          <Route path="/"        element={<Login />} />
          <Route path="/login"   element={<Login />} />

          <Route path="/admin"   element={<PrivateRoute roles={['admin']}><AdminDashboard /></PrivateRoute>} />
          <Route path="/doctor"  element={<PrivateRoute roles={['doctor', 'admin']}><DoctorDashboard /></PrivateRoute>} />
          <Route path="/patient" element={<PrivateRoute roles={['patient', 'admin']}><PatientDashboard /></PrivateRoute>} />
          
          <Route path="*"        element={<Navigate to="/" replace />} />
        </Routes>
      </main>
    </Router>
  );
}

export default AppRoutes;
