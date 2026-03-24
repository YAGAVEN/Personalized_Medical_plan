import React, { useState } from 'react';
import { Routes, Route, Link, useLocation } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import { useHealth } from '../hooks/useHealth';
import {
  Hospital,
  Users,
  Brain,
  Database,
  Settings,
  LogOut,
  Menu,
  X,
  Activity,
  AlertTriangle,
  CheckCircle,
  Clock
} from 'lucide-react';

// Sub-pages for Hospital Dashboard
function HospitalOverview() {
  const { health } = useHealth();
  
  const stats = [
    { 
      name: 'Active Patients', 
      value: '2,847', 
      change: '+12%', 
      icon: Users,
      color: 'text-blue-600',
      bgColor: 'bg-blue-100' 
    },
    { 
      name: 'AI Queries Today', 
      value: '156', 
      change: '+8%', 
      icon: Brain,
      color: 'text-purple-600',
      bgColor: 'bg-purple-100' 
    },
    { 
      name: 'System Health', 
      value: health?.status === 'healthy' ? 'Good' : 'Issues', 
      change: health?.status === 'healthy' ? 'All services up' : 'Check services',
      icon: Activity,
      color: health?.status === 'healthy' ? 'text-green-600' : 'text-red-600',
      bgColor: health?.status === 'healthy' ? 'bg-green-100' : 'bg-red-100'
    },
    { 
      name: 'Avg Response Time', 
      value: '2.1s', 
      change: '-0.3s', 
      icon: Clock,
      color: 'text-indigo-600',
      bgColor: 'bg-indigo-100' 
    },
  ];

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Hospital Dashboard</h1>
        <p className="mt-1 text-sm text-gray-500">
          Overview of your medical AI platform performance
        </p>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 gap-5 sm:grid-cols-2 lg:grid-cols-4">
        {stats.map((stat) => {
          const IconComponent = stat.icon;
          return (
            <div key={stat.name} className="card">
              <div className="flex items-center">
                <div className={`flex-shrink-0 ${stat.bgColor} p-3 rounded-lg`}>
                  <IconComponent className={`h-6 w-6 ${stat.color}`} />
                </div>
                <div className="ml-4">
                  <p className="text-sm font-medium text-gray-500">{stat.name}</p>
                  <p className="text-2xl font-bold text-gray-900">{stat.value}</p>
                  <p className="text-sm text-gray-600">{stat.change}</p>
                </div>
              </div>
            </div>
          );
        })}
      </div>

      {/* System Status */}
      {health && (
        <div className="card">
          <h2 className="text-lg font-medium text-gray-900 mb-4">System Status</h2>
          <div className="grid grid-cols-2 md:grid-cols-3 gap-4">
            {Object.entries(health.services).map(([service, status]) => (
              <div key={service} className="flex items-center space-x-2">
                {status ? (
                  <CheckCircle className="h-5 w-5 text-green-500" />
                ) : (
                  <AlertTriangle className="h-5 w-5 text-red-500" />
                )}
                <span className="text-sm font-medium capitalize">
                  {service.replace('_', ' ')}
                </span>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Quick Actions */}
      <div className="card">
        <h2 className="text-lg font-medium text-gray-900 mb-4">Quick Actions</h2>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
          <Link
            to="/hospital/patients"
            className="p-4 border border-gray-200 rounded-lg hover:border-medical-500 hover:shadow-sm transition-colors"
          >
            <Users className="h-8 w-8 text-medical-600 mb-2" />
            <h3 className="font-medium text-gray-900">Manage Patients</h3>
            <p className="text-sm text-gray-500">Add, edit, or view patient records</p>
          </Link>
          
          <Link
            to="/hospital/query"
            className="p-4 border border-gray-200 rounded-lg hover:border-medical-500 hover:shadow-sm transition-colors"
          >
            <Brain className="h-8 w-8 text-medical-600 mb-2" />
            <h3 className="font-medium text-gray-900">AI Query</h3>
            <p className="text-sm text-gray-500">Get AI-powered medical insights</p>
          </Link>
          
          <Link
            to="/hospital/data"
            className="p-4 border border-gray-200 rounded-lg hover:border-medical-500 hover:shadow-sm transition-colors"
          >
            <Database className="h-8 w-8 text-medical-600 mb-2" />
            <h3 className="font-medium text-gray-900">Data Management</h3>
            <p className="text-sm text-gray-500">Import and manage medical data</p>
          </Link>
        </div>
      </div>
    </div>
  );
}

function PatientManagement() {
  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Patient Management</h1>
        <p className="mt-1 text-sm text-gray-500">
          Manage patient records and medical data
        </p>
      </div>
      
      <div className="card">
        <p className="text-gray-600">Patient management interface coming soon...</p>
      </div>
    </div>
  );
}

function AIQuery() {
  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">AI Medical Query</h1>
        <p className="mt-1 text-sm text-gray-500">
          Get AI-powered medical insights with evidence-based recommendations
        </p>
      </div>
      
      <div className="card">
        <p className="text-gray-600">AI query interface coming soon...</p>
      </div>
    </div>
  );
}

function DataManagement() {
  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Data Management</h1>
        <p className="mt-1 text-sm text-gray-500">
          Import and manage patient data and medical documents
        </p>
      </div>
      
      <div className="card">
        <p className="text-gray-600">Data management interface coming soon...</p>
      </div>
    </div>
  );
}

function HospitalSettings() {
  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Settings</h1>
        <p className="mt-1 text-sm text-gray-500">
          Configure hospital preferences and system settings
        </p>
      </div>
      
      <div className="card">
        <p className="text-gray-600">Settings interface coming soon...</p>
      </div>
    </div>
  );
}

export function HospitalDashboard() {
  const { user, logout } = useAuth();
  const location = useLocation();
  const [sidebarOpen, setSidebarOpen] = useState(false);

  const navigation = [
    { name: 'Overview', href: '/hospital', icon: Hospital, current: location.pathname === '/hospital' },
    { name: 'Patients', href: '/hospital/patients', icon: Users, current: location.pathname === '/hospital/patients' },
    { name: 'AI Query', href: '/hospital/query', icon: Brain, current: location.pathname === '/hospital/query' },
    { name: 'Data', href: '/hospital/data', icon: Database, current: location.pathname === '/hospital/data' },
    { name: 'Settings', href: '/hospital/settings', icon: Settings, current: location.pathname === '/hospital/settings' },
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
            className="-ml-0.5 -mt-0.5 h-12 w-12 inline-flex items-center justify-center rounded-md text-gray-500 hover:text-gray-900 focus:outline-none focus:ring-2 focus:ring-inset focus:ring-medical-500"
            onClick={() => setSidebarOpen(true)}
          >
            <Menu className="h-6 w-6" />
          </button>
        </div>
        
        <main className="flex-1 relative overflow-y-auto focus:outline-none bg-white">
          <div className="py-6">
            <div className="max-w-7xl mx-auto px-4 sm:px-6 md:px-8">
              <Routes>
                <Route index element={<HospitalOverview />} />
                <Route path="patients" element={<PatientManagement />} />
                <Route path="query" element={<AIQuery />} />
                <Route path="data" element={<DataManagement />} />
                <Route path="settings" element={<HospitalSettings />} />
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
          <div className="h-8 w-8 bg-hospital-600 rounded-lg flex items-center justify-center">
            <Hospital className="h-5 w-5 text-white" />
          </div>
          <div className="ml-3">
            <h1 className="text-lg font-semibold text-gray-900">MedPlan</h1>
            <p className="text-xs text-gray-500">Hospital Portal</p>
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
                  ? 'bg-hospital-100 text-hospital-900'
                  : 'text-gray-600 hover:bg-gray-50 hover:text-gray-900'
              }`}
            >
              <IconComponent
                className={`mr-3 flex-shrink-0 h-5 w-5 ${
                  item.current ? 'text-hospital-500' : 'text-gray-400 group-hover:text-gray-500'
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
              {user?.name?.[0]?.toUpperCase() || 'H'}
            </span>
          </div>
          <div className="ml-3">
            <p className="text-sm font-medium text-gray-700">{user?.name || 'Hospital Staff'}</p>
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