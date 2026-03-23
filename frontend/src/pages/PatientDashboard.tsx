import React, { useState } from 'react';
import { Routes, Route, Link, useLocation } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import {
  User,
  Heart,
  FileText,
  Calendar,
  Settings,
  LogOut,
  Menu,
  X,
  Activity,
  Pill,
  TestTube,
  TrendingUp
} from 'lucide-react';

// Sub-pages for Patient Dashboard
function PatientOverview() {
  const { user } = useAuth();
  
  const healthMetrics = [
    { 
      name: 'Blood Pressure', 
      value: '120/80', 
      status: 'Normal',
      icon: Activity,
      color: 'text-green-600',
      bgColor: 'bg-green-100' 
    },
    { 
      name: 'Heart Rate', 
      value: '72 bpm', 
      status: 'Normal',
      icon: Heart,
      color: 'text-blue-600',
      bgColor: 'bg-blue-100' 
    },
    { 
      name: 'BMI', 
      value: '23.4', 
      status: 'Healthy',
      icon: TrendingUp,
      color: 'text-green-600',
      bgColor: 'bg-green-100' 
    },
    { 
      name: 'Last Checkup', 
      value: '2 weeks ago', 
      status: 'Recent',
      icon: Calendar,
      color: 'text-purple-600',
      bgColor: 'bg-purple-100' 
    },
  ];

  const upcomingAppointments = [
    { date: '2026-03-28', time: '10:00 AM', doctor: 'Dr. Sarah Johnson', type: 'Follow-up' },
    { date: '2026-04-15', time: '2:30 PM', doctor: 'Dr. Michael Chen', type: 'Lab Results' },
  ];

  const recentMedications = [
    { name: 'Metformin', dosage: '500mg', frequency: 'Twice daily', status: 'Active' },
    { name: 'Lisinopril', dosage: '10mg', frequency: 'Once daily', status: 'Active' },
  ];

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Welcome back, {user?.name || 'Patient'}</h1>
        <p className="mt-1 text-sm text-gray-500">
          Here's your health summary and upcoming activities
        </p>
      </div>

      {/* Health Metrics */}
      <div className="grid grid-cols-1 gap-5 sm:grid-cols-2 lg:grid-cols-4">
        {healthMetrics.map((metric) => {
          const IconComponent = metric.icon;
          return (
            <div key={metric.name} className="card">
              <div className="flex items-center">
                <div className={`flex-shrink-0 ${metric.bgColor} p-3 rounded-lg`}>
                  <IconComponent className={`h-6 w-6 ${metric.color}`} />
                </div>
                <div className="ml-4">
                  <p className="text-sm font-medium text-gray-500">{metric.name}</p>
                  <p className="text-xl font-bold text-gray-900">{metric.value}</p>
                  <p className={`text-sm ${metric.color}`}>{metric.status}</p>
                </div>
              </div>
            </div>
          );
        })}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Upcoming Appointments */}
        <div className="card">
          <h2 className="text-lg font-medium text-gray-900 mb-4">Upcoming Appointments</h2>
          <div className="space-y-3">
            {upcomingAppointments.map((appointment, index) => (
              <div key={index} className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
                <div>
                  <p className="font-medium text-gray-900">{appointment.doctor}</p>
                  <p className="text-sm text-gray-600">{appointment.type}</p>
                  <p className="text-sm text-gray-500">{appointment.date} at {appointment.time}</p>
                </div>
                <Calendar className="h-5 w-5 text-patient-600" />
              </div>
            ))}
          </div>
          <Link
            to="/patient/appointments"
            className="mt-4 text-sm text-patient-600 hover:text-patient-700 font-medium"
          >
            View all appointments →
          </Link>
        </div>

        {/* Current Medications */}
        <div className="card">
          <h2 className="text-lg font-medium text-gray-900 mb-4">Current Medications</h2>
          <div className="space-y-3">
            {recentMedications.map((medication, index) => (
              <div key={index} className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
                <div>
                  <p className="font-medium text-gray-900">{medication.name}</p>
                  <p className="text-sm text-gray-600">{medication.dosage} • {medication.frequency}</p>
                  <span className="inline-flex items-center px-2 py-1 rounded-full text-xs font-medium bg-green-100 text-green-800">
                    {medication.status}
                  </span>
                </div>
                <Pill className="h-5 w-5 text-patient-600" />
              </div>
            ))}
          </div>
          <Link
            to="/patient/medications"
            className="mt-4 text-sm text-patient-600 hover:text-patient-700 font-medium"
          >
            View all medications →
          </Link>
        </div>
      </div>

      {/* Quick Actions */}
      <div className="card">
        <h2 className="text-lg font-medium text-gray-900 mb-4">Quick Actions</h2>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
          <Link
            to="/patient/health-records"
            className="p-4 border border-gray-200 rounded-lg hover:border-patient-500 hover:shadow-sm transition-colors"
          >
            <FileText className="h-8 w-8 text-patient-600 mb-2" />
            <h3 className="font-medium text-gray-900">Health Records</h3>
            <p className="text-sm text-gray-500">View your medical history and reports</p>
          </Link>
          
          <Link
            to="/patient/lab-results"
            className="p-4 border border-gray-200 rounded-lg hover:border-patient-500 hover:shadow-sm transition-colors"
          >
            <TestTube className="h-8 w-8 text-patient-600 mb-2" />
            <h3 className="font-medium text-gray-900">Lab Results</h3>
            <p className="text-sm text-gray-500">Check your latest test results</p>
          </Link>
          
          <Link
            to="/patient/treatment-plan"
            className="p-4 border border-gray-200 rounded-lg hover:border-patient-500 hover:shadow-sm transition-colors"
          >
            <Heart className="h-8 w-8 text-patient-600 mb-2" />
            <h3 className="font-medium text-gray-900">Treatment Plan</h3>
            <p className="text-sm text-gray-500">View your personalized care plan</p>
          </Link>
        </div>
      </div>
    </div>
  );
}

function HealthRecords() {
  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Health Records</h1>
        <p className="mt-1 text-sm text-gray-500">
          Your complete medical history and documentation
        </p>
      </div>
      
      <div className="card">
        <p className="text-gray-600">Health records interface coming soon...</p>
      </div>
    </div>
  );
}

function LabResults() {
  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Lab Results</h1>
        <p className="mt-1 text-sm text-gray-500">
          Your latest laboratory test results and trends
        </p>
      </div>
      
      <div className="card">
        <p className="text-gray-600">Lab results interface coming soon...</p>
      </div>
    </div>
  );
}

function TreatmentPlan() {
  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Treatment Plan</h1>
        <p className="mt-1 text-sm text-gray-500">
          Your personalized medical treatment and care plan
        </p>
      </div>
      
      <div className="card">
        <p className="text-gray-600">Treatment plan interface coming soon...</p>
      </div>
    </div>
  );
}

function Appointments() {
  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Appointments</h1>
        <p className="mt-1 text-sm text-gray-500">
          Manage your medical appointments and consultations
        </p>
      </div>
      
      <div className="card">
        <p className="text-gray-600">Appointments interface coming soon...</p>
      </div>
    </div>
  );
}

function PatientSettings() {
  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Settings</h1>
        <p className="mt-1 text-sm text-gray-500">
          Manage your account preferences and privacy settings
        </p>
      </div>
      
      <div className="card">
        <p className="text-gray-600">Settings interface coming soon...</p>
      </div>
    </div>
  );
}

export function PatientDashboard() {
  const { user, logout } = useAuth();
  const location = useLocation();
  const [sidebarOpen, setSidebarOpen] = useState(false);

  const navigation = [
    { name: 'Overview', href: '/patient', icon: User, current: location.pathname === '/patient' },
    { name: 'Health Records', href: '/patient/health-records', icon: FileText, current: location.pathname === '/patient/health-records' },
    { name: 'Lab Results', href: '/patient/lab-results', icon: TestTube, current: location.pathname === '/patient/lab-results' },
    { name: 'Treatment Plan', href: '/patient/treatment-plan', icon: Heart, current: location.pathname === '/patient/treatment-plan' },
    { name: 'Appointments', href: '/patient/appointments', icon: Calendar, current: location.pathname === '/patient/appointments' },
    { name: 'Settings', href: '/patient/settings', icon: Settings, current: location.pathname === '/patient/settings' },
  ];

  return (
    <div className="flex h-screen bg-gray-100">
      {/* Mobile sidebar */}
      <div className={`fixed inset-0 flex z-40 md:hidden ${sidebarOpen ? '' : 'hidden'}`}>
        <div className="fixed inset-0 bg-gray-600 bg-opacity-75" onClick={() => setSidebarOpen(false)} />
        <div className="relative flex-1 flex flex-col max-w-xs w-full bg-white">
          <div className="absolute top-0 right-0 -mr-12 pt-2">
            <button
              type="button"
              className="ml-1 flex items-center justify-center h-10 w-10 rounded-full focus:outline-none focus:ring-2 focus:ring-inset focus:ring-white"
              onClick={() => setSidebarOpen(false)}
            >
              <X className="h-6 w-6 text-white" />
            </button>
          </div>
          <SidebarContent navigation={navigation} user={user} logout={logout} />
        </div>
      </div>

      {/* Static sidebar for desktop */}
      <div className="hidden md:flex md:flex-shrink-0">
        <div className="flex flex-col w-64">
          <SidebarContent navigation={navigation} user={user} logout={logout} />
        </div>
      </div>

      {/* Main content */}
      <div className="flex flex-col w-0 flex-1 overflow-hidden">
        <div className="md:hidden pl-1 pt-1 sm:pl-3 sm:pt-3 bg-white border-b">
          <button
            type="button"
            className="-ml-0.5 -mt-0.5 h-12 w-12 inline-flex items-center justify-center rounded-md text-gray-500 hover:text-gray-900 focus:outline-none focus:ring-2 focus:ring-inset focus:ring-patient-500"
            onClick={() => setSidebarOpen(true)}
          >
            <Menu className="h-6 w-6" />
          </button>
        </div>
        
        <main className="flex-1 relative overflow-y-auto focus:outline-none bg-white">
          <div className="py-6">
            <div className="max-w-7xl mx-auto px-4 sm:px-6 md:px-8">
              <Routes>
                <Route index element={<PatientOverview />} />
                <Route path="health-records" element={<HealthRecords />} />
                <Route path="lab-results" element={<LabResults />} />
                <Route path="treatment-plan" element={<TreatmentPlan />} />
                <Route path="appointments" element={<Appointments />} />
                <Route path="settings" element={<PatientSettings />} />
              </Routes>
            </div>
          </div>
        </main>
      </div>
    </div>
  );
}

function SidebarContent({ 
  navigation, 
  user, 
  logout 
}: { 
  navigation: any[];
  user: any;
  logout: () => void;
}) {
  return (
    <div className="flex flex-col h-full bg-white border-r border-gray-200">
      {/* Logo */}
      <div className="flex items-center flex-shrink-0 px-4 py-4 border-b">
        <div className="flex items-center">
          <div className="h-8 w-8 bg-patient-600 rounded-lg flex items-center justify-center">
            <Heart className="h-5 w-5 text-white" />
          </div>
          <div className="ml-3">
            <h1 className="text-lg font-semibold text-gray-900">MedPlan</h1>
            <p className="text-xs text-gray-500">Patient Portal</p>
          </div>
        </div>
      </div>

      {/* Navigation */}
      <nav className="mt-5 flex-1 px-2 bg-white space-y-1">
        {navigation.map((item) => {
          const IconComponent = item.icon;
          return (
            <Link
              key={item.name}
              to={item.href}
              className={`group flex items-center px-2 py-2 text-sm font-medium rounded-md transition-colors ${
                item.current
                  ? 'bg-patient-100 text-patient-900'
                  : 'text-gray-600 hover:bg-gray-50 hover:text-gray-900'
              }`}
            >
              <IconComponent
                className={`mr-3 flex-shrink-0 h-5 w-5 ${
                  item.current ? 'text-patient-500' : 'text-gray-400 group-hover:text-gray-500'
                }`}
              />
              {item.name}
            </Link>
          );
        })}
      </nav>

      {/* User section */}
      <div className="flex-shrink-0 px-4 py-4 border-t">
        <div className="flex items-center">
          <div className="h-8 w-8 bg-gray-300 rounded-full flex items-center justify-center">
            <span className="text-sm font-medium text-gray-700">
              {user?.name?.[0]?.toUpperCase() || 'P'}
            </span>
          </div>
          <div className="ml-3">
            <p className="text-sm font-medium text-gray-700">{user?.name || 'Patient'}</p>
            <p className="text-xs text-gray-500">{user?.email}</p>
          </div>
        </div>
        <button
          onClick={logout}
          className="mt-2 w-full group flex items-center px-2 py-2 text-sm font-medium rounded-md text-gray-600 hover:bg-gray-50 hover:text-gray-900 transition-colors"
        >
          <LogOut className="mr-3 flex-shrink-0 h-4 w-4 text-gray-400 group-hover:text-gray-500" />
          Sign out
        </button>
      </div>
    </div>
  );
}