import axios, { AxiosInstance, AxiosRequestConfig } from 'axios';

// Create axios instance
const api: AxiosInstance = axios.create({
  baseURL: process.env.NEXT_PUBLIC_API_URL || 'http://127.0.0.1:8000',
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor to add auth token
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('access_token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor for error handling
api.interceptors.response.use(
  (response) => response,
  (error) => {
    // Handle token expiration or unauthorized access
    if (error.response?.status === 401) {
      // Clear auth data and redirect to login
      localStorage.removeItem('access_token');
      localStorage.removeItem('user');
      // You might want to dispatch an event or use a state management solution
      window.dispatchEvent(new Event('authExpired'));
    }
    return Promise.reject(error);
  }
);

// Auth APIs
export const authAPI = {
  register: (data: { email: string; password: string; role?: 'hr' | 'employee' }) =>
    api.post('/auth/register', data),

  login: (data: { email: string; password: string }) =>
    api.post('/auth/login', data).then(response => {
        if (response.data.access_token) {
            authAPI.setToken(response.data.access_token);
        }
        return response;
    }),

  // Helper to set token after login
  setToken: (token: string) => localStorage.setItem('access_token', token),

  // Helper to get token
  getToken: () => localStorage.getItem('access_token'),

  // Helper to clear token
  clearToken: () => localStorage.removeItem('access_token'),
};

// Attendance APIs
export const attendanceAPI = {
  checkin: () => api.post('/attendance/checkin'),

  checkout: () => api.post('/attendance/checkout'),

  getMyAttendance: () => api.get('/attendance/me'),
};

// Leave APIs
export const leaveAPI = {
  apply: (data: {
    type: string;
    from: string;
    to: string;
    reason: string
  }) => api.post('/leave/apply', data),

  getMyLeaves: (userId: string) => api.get(`/leave/me/${userId}`),

  approveLeave: (leaveId: number) => api.put(`/leave/approve/${leaveId}`),

  // Admin APIs
  getAllLeaves: () => api.get('/admin/leaves'),

  approveLeaveAdmin: (leaveId: number) => api.put(`/admin/leaves/${leaveId}/approve`),

  rejectLeaveAdmin: (leaveId: number) => api.put(`/admin/leaves/${leaveId}/reject`),
};

// Dashboard APIs
export const dashboardAPI = {
  getStats: () => api.get('/dashboard/stats'),
};

// Profile APIs
export const profileAPI = {
  getMyProfile: (userId: string) => api.get(`/profile/me/${userId}`),

  updateProfile: (userId: string, data: Partial<{
    name: string;
    email: string;
    phone: string;
    location: string;
    role?: string;
    dept?: string;
    salary?: string;
  }>) => api.put(`/profile/update/${userId}`, data),

  getAllEmployees: () => api.get('/profile/employees'),
};

// Payroll APIs
export const payrollAPI = {
  createPayroll: (data: any) => api.post('/payroll/create', data),

  getMyPayroll: (userId: string) => api.get(`/payroll/me/${userId}`),

  getAllPayroll: () => api.get('/payroll/all'),

  updatePayroll: (payrollId: number, data: Partial<{
    // Define payroll fields based on your backend
    basePay?: number;
    bonuses?: number;
    deductions?: number;
    netPay?: number;
    month?: string;
    year?: number;
  }>) => api.put(`/payroll/update/${payrollId}`, data),
};

// AI APIs
export const aiAPI = {
  getPayrollAudit: () => api.get('/ai/payroll-audit'),

  getLeaveApprovalScore: (data: LeaveApprovalRequest) => api.post('/ai/leave-approval', data),
};

// Type definitions for our API responses
export type User = {
  id: string;
  email: string;
  name: string;
  role: 'hr' | 'employee';
  // Add other fields as needed
};

export type Employee = {
  id: string;
  name: string;
  role: string;
  dept: string;
  initials: string;
  color: string;
  email: string;
  phone: string;
  location: string;
  salary: string;
  status: 'Present' | 'Absent' | 'Half-day' | 'Leave';
};

export type Leave = {
  id: number;
  employee: string;
  type: string;
  dates: string;
  days: number;
  status: 'Pending' | 'Approved' | 'Rejected';
  reason: string;
};

export type PayrollAnomaly = {
  id: number;
  employee: string;
  employeeId: string;
  type: 'Missing Checkout' | 'Duplicate Attendance' | 'Attendance without Check-in' | 'Future Date Entry';
  date: string;
  severity: 'High' | 'Medium' | 'Low';
  explanation: string;
  riskScore: number;
};

export type LeaveAIRecommendation = {
  employee: string;
  attendance: number;
  previousLeaves: number;
  requestedDays: number;
  score: number;
  recommendation: 'APPROVE' | 'REVIEW' | 'REJECT';
  confidence: number;
  reason: string;
};

export type DashboardStats = {
  // Define based on your backend response
  activeEmployees: string;
  pendingRequests: string;
  hoursThisWeek: string;
  // Add other stats as needed
};

export type PayrollData = {
  id: number;
  employeeId: string;
  // Add other payroll fields
};

export type LeaveApprovalRequest = {
  user_id: number;
  leave_type: string;
  start_date: string; // ISO date string
  end_date: string;   // ISO date string
  reason?: string;
};

export default api;