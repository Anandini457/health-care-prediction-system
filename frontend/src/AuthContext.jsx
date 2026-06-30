import React, { createContext, useState, useContext, useEffect, useCallback } from 'react';
import { loginApi, checkHealth } from './services/api';

const AuthContext = createContext();

export const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(null);
  const [backendOk, setBackendOk] = useState(null);
  const [loading, setLoading] = useState(true);

  // ── Health-check on mount ────────────────────────────────────────────────
  useEffect(() => {
    checkHealth()
      .then(() => { console.log('[Frontend] Backend running ✓'); setBackendOk(true); })
      .catch(() => { console.error('[Frontend] Backend not connected ✗'); setBackendOk(false); });
  }, []);

  // ── Restore session from localStorage ───────────────────────────────────
  useEffect(() => {
    const initAuth = async () => {
      const token = localStorage.getItem('jwt_token');
      const savedUser = localStorage.getItem('current_user');
      if (token && savedUser) {
        try {
          setUser(JSON.parse(savedUser));
          console.log('[Auth] Session restored ✓');
        } catch (err) {
          console.warn('[Auth] Failed to restore session, clearing.');
          localStorage.removeItem('jwt_token');
          localStorage.removeItem('current_user');
          setUser(null);
        }
      }
      setLoading(false);
    };
    initAuth();
  }, []);

  const login = useCallback(async (username, password) => {
    const data = await loginApi(username, password);
    
    if (data.success === false) {
      throw new Error(data.message || "Invalid credentials");
    }

    const u = {
      username: username,
      role: data.user?.role || data.role,
      name: data.user?.name || data.name || username,
      patient_id: data.user?.patient_id || data.patient_id,
      doctor_id: data.user?.doctor_id || data.doctor_id
    };

    localStorage.setItem('jwt_token', data.token || 'demo-token');
    localStorage.setItem('current_user', JSON.stringify(u));
    setUser(u);
    console.log(`[Auth] Logged in as ${u.name} (${u.role})`);
    return u;
  }, []);


  // ── Logout ───────────────────────────────────────────────────────────────
  const logout = useCallback(() => {
    localStorage.removeItem('jwt_token');
    localStorage.removeItem('current_user');
    setUser(null);
    window.location.href = '/';
  }, []);

  return (
    <AuthContext.Provider value={{ user, login, logout, backendOk, loading }}>
      {children}
    </AuthContext.Provider>
  );
};

export const useAuth = () => useContext(AuthContext);