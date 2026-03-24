import React from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { AuthProvider, useAuth } from './contexts/AuthContext';
import { LoginPage } from './pages/LoginPage';
import { HospitalDashboard } from './pages/HospitalDashboard';
import { PatientDashboard } from './pages/PatientDashboard';
import { LoadingSpinner } from './components/LoadingSpinner';
import { UserRole } from './types';

// Create a client
const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      retry: 1,
      staleTime: 5 * 60 * 1000, // 5 minutes
    },
  },
});

function ProtectedRoute({ 
  children, 
  requiredRole 
}: { 
  children: React.ReactNode;
  requiredRole?: UserRole;
}) {
  const { isAuthenticated, user, isLoading } = useAuth();

  if (isLoading) {
    return <LoadingSpinner />;
  }

  if (!isAuthenticated || !user) {
    return <Navigate to="/login" replace />;
  }

  if (requiredRole && user.role !== requiredRole) {
    // Redirect to appropriate dashboard based on user role
    const dashboardPath = user.role === UserRole.HOSPITAL ? '/hospital' : '/patient';
    return <Navigate to={dashboardPath} replace />;
  }

  return <>{children}</>;
}

function AppRoutes() {
  const { isAuthenticated, user } = useAuth();

  return (
    <Routes>
      <Route 
        path="/login" 
        element={
          isAuthenticated ? (
            <Navigate 
              to={user?.role === UserRole.HOSPITAL ? '/hospital' : '/patient'} 
              replace 
            />
          ) : (
            <LoginPage />
          )
        } 
      />
      
      <Route
        path="/hospital/*"
        element={
          <ProtectedRoute requiredRole={UserRole.HOSPITAL}>
            <HospitalDashboard />
          </ProtectedRoute>
        }
      />
      
      <Route
        path="/patient/*"
        element={
          <ProtectedRoute requiredRole={UserRole.PATIENT}>
            <PatientDashboard />
          </ProtectedRoute>
        }
      />
      
      <Route
        path="/"
        element={
          isAuthenticated ? (
            <Navigate 
              to={user?.role === UserRole.HOSPITAL ? '/hospital' : '/patient'} 
              replace 
            />
          ) : (
            <Navigate to="/login" replace />
          )
        }
      />
      
      {/* Catch all route */}
      <Route 
        path="*" 
        element={<Navigate to="/" replace />} 
      />
    </Routes>
  );
}

function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <AuthProvider>
        <Router>
          <div className="min-h-screen bg-gray-50">
            <AppRoutes />
          </div>
        </Router>
      </AuthProvider>
    </QueryClientProvider>
  );
}

export default App;