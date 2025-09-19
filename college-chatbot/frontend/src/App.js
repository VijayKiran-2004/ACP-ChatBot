import React from 'react';
import { Routes, Route, Navigate } from 'react-router-dom';
import styled from 'styled-components';
import { useAuth } from './contexts/AuthContext';

// Components
import Navbar from './components/Navbar';
import Sidebar from './components/Sidebar';
import ChatInterface from './components/ChatInterface';
import Login from './components/Login';
import Dashboard from './components/Dashboard';
import AdminDashboard from './components/AdminDashboard';
import Profile from './components/Profile';
import PortalBrowser from './components/PortalBrowser';
import FAQ from './components/FAQ';
import Notifications from './components/Notifications';

const AppContainer = styled.div`
  display: flex;
  min-height: 100vh;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
`;

const MainContent = styled.div`
  flex: 1;
  display: flex;
  flex-direction: column;
  margin-left: ${props => props.sidebarOpen ? '280px' : '0'};
  transition: margin-left 0.3s ease;
  
  @media (max-width: 768px) {
    margin-left: 0;
  }
`;

const ContentArea = styled.div`
  flex: 1;
  padding: 20px;
  overflow-y: auto;
`;

function App() {
  const { user, isLoading } = useAuth();

  if (isLoading) {
    return (
      <AppContainer>
        <div style={{ 
          display: 'flex', 
          justifyContent: 'center', 
          alignItems: 'center', 
          height: '100vh',
          color: 'white',
          fontSize: '18px'
        }}>
          Loading...
        </div>
      </AppContainer>
    );
  }

  return (
    <AppContainer>
      <Navbar />
      {user && <Sidebar />}
      
      <MainContent sidebarOpen={user}>
        <ContentArea>
          <Routes>
            <Route 
              path="/login" 
              element={!user ? <Login /> : <Navigate to="/" replace />} 
            />
            
            <Route 
              path="/" 
              element={user ? <Dashboard /> : <Navigate to="/login" replace />} 
            />
            
            <Route 
              path="/chat" 
              element={user ? <ChatInterface /> : <Navigate to="/login" replace />} 
            />
            
            <Route 
              path="/admin" 
              element={user?.is_admin ? <AdminDashboard /> : <Navigate to="/" replace />} 
            />
            
            <Route 
              path="/profile" 
              element={user ? <Profile /> : <Navigate to="/login" replace />} 
            />
            
            <Route 
              path="/portals" 
              element={user ? <PortalBrowser /> : <Navigate to="/login" replace />} 
            />
            
            <Route 
              path="/faq" 
              element={user ? <FAQ /> : <Navigate to="/login" replace />} 
            />
            
            <Route 
              path="/notifications" 
              element={user ? <Notifications /> : <Navigate to="/login" replace />} 
            />
            
            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
        </ContentArea>
      </MainContent>
    </AppContainer>
  );
}

export default App;
