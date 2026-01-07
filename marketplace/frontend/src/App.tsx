import React from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { ReactQueryDevtools } from '@tanstack/react-query-devtools';
import { ToastContainer } from 'react-toastify';
import { AuthProvider } from './contexts/AuthContext';
import { ThemeProvider } from './contexts/ThemeContext';
import { LanguageProvider } from './contexts/LanguageContext';
import { WebSocketProvider } from './contexts/WebSocketContext';
import Layout from './components/Layout/Layout';
import Home from './pages/Home/Home';
import Login from './pages/Auth/Login';
import Register from './pages/Auth/Register';
import Dashboard from './pages/Dashboard/Dashboard';
import ServiceRequests from './pages/Services/ServiceRequests';
import CreateServiceRequest from './pages/Services/CreateServiceRequest';
import TechnicianProfile from './pages/Profile/TechnicianProfile';
import CustomerProfile from './pages/Profile/CustomerProfile';
import Messages from './pages/Messages/Messages';
import Notifications from './pages/Notifications/Notifications';
import Payment from './pages/Payment/Payment';
import AdminVerification from './pages/Admin/AdminVerification';
import ProtectedRoute from './components/Auth/ProtectedRoute';
import './App.css';
import 'react-toastify/dist/ReactToastify.css';

// Create a client
const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      retry: 1,
      refetchOnWindowFocus: false,
      staleTime: 5 * 60 * 1000, // 5 minutes
    },
  },
});

function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <ThemeProvider>
        <LanguageProvider>
          <AuthProvider>
            <WebSocketProvider>
              <Router>
                <div className="App">
                  <Routes>
                    {/* Public Routes */}
                    <Route path="/login" element={<Login />} />
                    <Route path="/register" element={<Register />} />
                    
                    {/* Protected Routes */}
                    <Route path="/" element={<ProtectedRoute><Layout /></ProtectedRoute>}>
                      <Route index element={<Home />} />
                      <Route path="dashboard" element={<Dashboard />} />
                      <Route path="services">
                        <Route index element={<ServiceRequests />} />
                        <Route path="create" element={<CreateServiceRequest />} />
                      </Route>
                      <Route path="profile">
                        <Route path="technician" element={<TechnicianProfile />} />
                        <Route path="customer" element={<CustomerProfile />} />
                      </Route>
                      <Route path="messages" element={<Messages />} />
                      <Route path="notifications" element={<Notifications />} />
                      <Route path="payment" element={<Payment />} />
                      <Route path="admin/verification" element={<AdminVerification />} />
                    </Route>
                  </Routes>
                  
                  <ToastContainer
                    position="top-right"
                    autoClose={5000}
                    hideProgressBar={false}
                    newestOnTop={false}
                    closeOnClick
                    rtl={false}
                    pauseOnFocusLoss
                    draggable
                    pauseOnHover
                    theme="colored"
                  />
                </div>
              </Router>
            </WebSocketProvider>
          </AuthProvider>
        </LanguageProvider>
      </ThemeProvider>
      
      {process.env.NODE_ENV === 'development' && (
        <ReactQueryDevtools initialIsOpen={false} />
      )}
    </QueryClientProvider>
  );
}

export default App;