import axios from 'axios';

const BASE_URL = import.meta.env.VITE_API_URL || "http://127.0.0.1:5000";

// --- CORE ENDPOINTS ---
export const getAdminDashboard = async () => {
  const res = await axios.get(`${BASE_URL}/admin-dashboard`);
  return res.data;
};

export const getDoctorDashboard = async () => {
  const res = await axios.get(`${BASE_URL}/doctor-dashboard`);
  return res.data;
};

export const getDoctorPatients = async (doctor_id) => {
  const res = await axios.get(`${BASE_URL}/doctor/patients`, { params: { doctor_id } });
  return res.data;
};

export const getAdminDoctors = async () => {
  const res = await axios.get(`${BASE_URL}/admin/doctors`);
  return res.data;
};

export const getPatientPortalData = async (patient_id) => {
  const res = await axios.get(`${BASE_URL}/patient-portal/${patient_id}`);
  return res.data;
};

export const getPatients = async () => {
  const res = await axios.get(`${BASE_URL}/patients`);
  return res.data;
};

export const getDoctors = async () => {
  const res = await axios.get(`${BASE_URL}/doctors`);
  return res.data;
};

export const getDashboardStats = async () => {
  const res = await axios.get(`${BASE_URL}/dashboard-stats`);
  return res.data;
};

// --- AUTH ---
export const loginApi = async (username, password) => {
  const res = await axios.post(`${BASE_URL}/login`, { username, password });
  return res.data;
};

// --- ACTIONS ---
export const triggerRiskPrediction = async () => {
  const res = await axios.post(`${BASE_URL}/predict-risk`);
  return res.data;
};

export const predictNoShow = async (patientData) => {
  const res = await axios.post(`${BASE_URL}/predict-risk`, patientData);
  return res.data;
};

// Health check
export const checkHealth = async () => {
  const res = await axios.get(`${BASE_URL}/health`);
  return res.data;
};

export const getPatientAppointments = async (patient_id) => {
  const res = await axios.get(`${BASE_URL}/patient/appointments`, { params: { patient_id } });
  return res.data;
};
