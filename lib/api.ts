import axios, { AxiosInstance, AxiosRequestConfig } from 'axios';

// Create axios instance
const api: AxiosInstance = axios.create({
  baseURL: process.env.NEXT_PUBLIC_API_URL || 'http://127.0.0.1:8000',
  timeout: 60000, // the free backend host can take a while to wake up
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
    if (error.response?.status === 401 && localStorage.getItem('access_token')) {
      localStorage.removeItem('access_token');
      window.dispatchEvent(new Event('authExpired'));
    }
    return Promise.reject(error);
  }
);

// Auth APIs
export const authAPI = {
  register: (data: {
    name: string;
    email: string;
    password: string;
    role: 'hr' | 'employee';
    employee_id: string;
    invite_code?: string;
  }) => api.post<User>('/auth/register', data),

  login: (data: { email: string; password: string }) =>
    api.post<{ access_token: string; user: User }>('/auth/login', data),

  me: () => api.get<User>('/auth/me'),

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

  getMyAttendance: () => api.get<{ check_in: string | null; check_out: string | null }[]>('/attendance/me'),
};

// Leave APIs
export const leaveAPI = {
  apply: (data: {
    leave_type: string;
    start_date: string;
    end_date: string;
    reason?: string;
  }) => api.post('/leave/apply', data),

  getMyLeaves: (userId: number) => api.get<LeaveRecord[]>(`/leave/me/${userId}`),

  // Admin APIs
  getAllLeaves: () => api.get<LeaveRecord[]>('/admin/leaves/'),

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

  getDirectory: () => api.get<(User & { status: Employee['status'] })[]>('/profile/directory'),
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

  getLeaveApprovalScore: () => api.get('/ai/leave-approval-score'),
};

// Type definitions for our API responses
export type User = {
  id: number;
  email: string;
  name: string | null;
  role: 'hr' | 'employee';
  department: string | null;
};

// A leave request as the API returns it
export type LeaveRecord = {
  id: number;
  user_id: number;
  leave_type: string;
  start_date: string;
  end_date: string;
  reason: string | null;
  status: Leave['status'];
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

const COLORS = ['amber', 'blue', 'cyan', 'rose'];

export function toEmployee(user: User & { status?: Employee['status'] }): Employee {
  const name = user.name || user.email;
  return {
    id: String(user.id),
    name,
    role: user.role === 'hr' ? 'HR / Admin' : 'Employee',
    dept: user.department || '',
    initials: name.split(/\s+/).map(part => part[0]).join('').slice(0, 2).toUpperCase(),
    color: COLORS[user.id % COLORS.length],
    email: user.email,
    phone: '',
    location: '',
    salary: '',
    status: user.status || 'Absent',
  };
}

export function toLeave(leave: LeaveRecord, employees: Employee[]): Leave {
  const days = (Date.parse(leave.end_date) - Date.parse(leave.start_date)) / 86_400_000 + 1;
  return {
    id: leave.id,
    employee: employees.find(e => e.id === String(leave.user_id))?.name || `User ${leave.user_id}`,
    type: leave.leave_type,
    dates: `${leave.start_date} to ${leave.end_date}`,
    days,
    status: leave.status,
    reason: leave.reason || '',
  };
}

// FastAPI sends validation problems as a list and other errors as text
export function errorMessage(error: any): string {
  const detail = error?.response?.data?.detail;
  if (typeof detail === 'string') return detail;
  if (Array.isArray(detail) && detail[0]?.msg) return detail[0].msg.replace(/^Value error, /, '');
  return error?.response ? 'Something went wrong. Please try again.' : 'Could not reach the server. Please try again.';
}

export default api;