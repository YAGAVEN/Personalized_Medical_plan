import axios from 'axios';
import type {
  HealthResponse,
  QueryRequest,
  QueryResponse,
  QueryResponseSimple,
  IngestRequest,
  IngestResponse,
  Patient,
} from '../types';

// Base URL for API requests
const BASE_URL = '/api';

// Create axios instance with common configuration
const apiClient = axios.create({
  baseURL: BASE_URL,
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor for adding auth tokens
apiClient.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('authToken');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => Promise.reject(error)
);

// Response interceptor for handling errors
apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      // Handle unauthorized access
      localStorage.removeItem('authToken');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

// API Service functions
export const apiService = {
  // Health check
  async getHealth(): Promise<HealthResponse> {
    const response = await apiClient.get<HealthResponse>('/health');
    return response.data;
  },

  // Medical queries
  async processQuery(request: QueryRequest): Promise<QueryResponse> {
    const response = await apiClient.post<QueryResponse>('/query', request);
    return response.data;
  },

  async processSimpleQuery(request: QueryRequest): Promise<QueryResponseSimple> {
    const response = await apiClient.post<QueryResponseSimple>('/query/simple', request);
    return response.data;
  },

  // Data ingestion
  async ingestData(request: IngestRequest): Promise<IngestResponse> {
    const response = await apiClient.post<IngestResponse>('/ingest', request);
    return response.data;
  },

  async ingestSampleData(): Promise<IngestResponse> {
    const response = await apiClient.post<IngestResponse>('/ingest/sample');
    return response.data;
  },

  // Mock endpoints for patient management (to be implemented in backend)
  async getPatients(): Promise<Patient[]> {
    // Mock implementation - replace with actual endpoint
    return [];
  },

  async getPatient(patientId: string): Promise<Patient | null> {
    // Mock implementation - replace with actual endpoint
    return null;
  },

  async createPatient(patient: Patient): Promise<Patient> {
    // Mock implementation - replace with actual endpoint
    return patient;
  },

  async updatePatient(patientId: string, patient: Partial<Patient>): Promise<Patient> {
    // Mock implementation - replace with actual endpoint
    return patient as Patient;
  },

  async deletePatient(patientId: string): Promise<boolean> {
    // Mock implementation - replace with actual endpoint
    return true;
  },
};

export default apiService;