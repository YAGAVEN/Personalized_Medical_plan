// API Types based on backend schemas

export enum QueryType {
  TREATMENT = 'treatment',
  DIAGNOSIS = 'diagnosis',
  RISK_ASSESSMENT = 'risk_assessment',
  MEDICATION_REVIEW = 'medication_review',
}

export enum LLMProvider {
  OLLAMA = 'ollama',
  GEMINI = 'gemini',
}

export enum VerificationStatus {
  VERIFIED = 'verified',
  CONTRADICTED = 'contradicted',
  INSUFFICIENT = 'insufficient',
  PENDING = 'pending',
}

export enum UserRole {
  HOSPITAL = 'hospital',
  PATIENT = 'patient',
}

// Patient Types
export interface Patient {
  patient_id: string;
  age?: number;
  gender?: string;
  vitals?: Record<string, number>;
  labs?: Record<string, number>;
  medications?: string[];
  diagnoses?: string[];
  polygenic_risk_scores?: Record<string, number>;
  genetic_markers?: Record<string, string>;
  medical_history?: string;
  family_history?: string;
  id?: number;
  created_at?: string;
  updated_at?: string;
}

// Query Types
export interface QueryRequest {
  patient_id: string;
  query_text: string;
  query_type: QueryType;
  include_citations: boolean;
  enable_verification: boolean;
}

export interface CitationItem {
  title: string;
  authors?: string;
  journal?: string;
  year?: number;
  doi?: string;
  pubmed_id?: string;
  url?: string;
  relevance_score: number;
  citation_context: string;
}

export interface EvidenceItem {
  claim_text: string;
  verification_status: VerificationStatus;
  confidence: number;
  supporting_sources: string[];
  contradicting_sources: string[];
}

export interface QueryResponse {
  query_id: number;
  patient_id: string;
  query_text: string;
  response_text: string;
  confidence_score: number;
  llm_used: LLMProvider;
  fallback_occurred: boolean;
  retrieved_chunks: string[];
  verification_passed: boolean;
  verification_summary: Record<string, any>;
  citations: CitationItem[];
  evidence: EvidenceItem[];
  latency_ms: number;
  tokens_used?: number;
  created_at: string;
}

export interface QueryResponseSimple {
  response: string;
  confidence: number;
  citations: string[];
  verification_passed: boolean;
  latency_ms: number;
}

// Health Check
export interface HealthResponse {
  status: string;
  version: string;
  timestamp: string;
  services: Record<string, boolean>;
}

// Ingest Types
export interface IngestRequest {
  patients?: Patient[];
  medical_documents?: Record<string, any>[];
}

export interface IngestResponse {
  patients_ingested: number;
  documents_ingested: number;
  embeddings_created: number;
  success: boolean;
  message: string;
}

// UI State Types
export interface User {
  id: string;
  role: UserRole;
  name: string;
  email: string;
}

export interface AuthState {
  user: User | null;
  isAuthenticated: boolean;
  isLoading: boolean;
}

// Component Props Types
export interface DashboardProps {
  userRole: UserRole;
}

export interface PatientCardProps {
  patient: Patient;
  onSelect?: (patient: Patient) => void;
}

export interface QueryFormProps {
  onSubmit: (query: QueryRequest) => void;
  isLoading: boolean;
}

export interface QueryResultProps {
  result: QueryResponse | QueryResponseSimple;
  showDetails?: boolean;
}