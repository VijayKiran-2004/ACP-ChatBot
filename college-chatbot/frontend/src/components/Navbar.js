import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import styled from 'styled-components';
import { motion } from 'framer-motion';
import { 
  FiMenu, 
  FiX, 
  FiUser, 
  FiLogOut, 
  FiSettings, 
  FiBell,
  FiMessageCircle,
  FiHome
} from 'react-icons/fi';
import { useAuth } from '../contexts/AuthContext';

const NavbarContainer = styled.nav`
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  z-index: 1000;
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(10px);
  border-bottom: 1px solid rgba(0, 0, 0, 0.1);
  padding: 0 20px;
  height: 70px;
  display: flex;
  align-items: center;
  justify-content: space-between;
`;

const Logo = styled(Link)`
  display: flex;
  align-items: center;
  gap: 12px;
  text-decoration: none;
  color: #667eea;
  font-size: 24px;
  font-weight: 700;
  
  &:hover {
    color: #764ba2;
  }
`;

const LogoIcon = styled.div`
  width: 40px;
  height: 40px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  font-size: 20px;
`;

const NavLinks = styled.div`
  display: flex;
  align-items: center;
  gap: 30px;
  
  @media (max-width: 768px) {
    display: ${props => props.isOpen ? 'flex' : 'none'};
    position: absolute;
    top: 100%;
    left: 0;
    right: 0;
    background: white;
    flex-direction: column;
    padding: 20px;
    box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
    border-radius: 0 0 12px 12px;
  }
`;

const NavLink = styled(Link)`
  display: flex;
  align-items: center;
  gap: 8px;
  text-decoration: none;
  color: #4a5568;
  font-weight: 500;
  padding: 8px 16px;
  border-radius: 8px;
  transition: all 0.2s ease;
  
  &:hover {
    background: #f7fafc;
    color: #667eea;
  }
  
  &.active {
    background: #667eea;
    color: white;
  }
`;

const UserMenu = styled.div`
  position: relative;
  display: flex;
  align-items: center;
  gap: 15px;
`;

const UserButton = styled.button`
  display: flex;
  align-items: center;
  gap: 8px;
  background: none;
  border: none;
  padding: 8px 12px;
  border-radius: 8px;
  cursor: pointer;
  transition: background 0.2s ease;
  
  &:hover {
    background: #f7fafc;
  }
`;

const UserAvatar = styled.div`
  width: 36px;
  height: 36px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  font-weight: 600;
  font-size: 14px;
`;

const DropdownMenu = styled(motion.div)`
  position: absolute;
  top: 100%;
  right: 0;
  background: white;
  border-radius: 12px;
  box-shadow: 0 10px 25px rgba(0, 0, 0, 0.1);
  border: 1px solid #e2e8f0;
  min-width: 200px;
  overflow: hidden;
  z-index: 1000;
`;

const DropdownItem = styled(Link)`
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px 16px;
  text-decoration: none;
  color: #4a5568;
  transition: background 0.2s ease;
  
  &:hover {
    background: #f7fafc;
  }
`;

const LogoutButton = styled.button`
  display: flex;
  align-items: center;
  gap: 12px;
  width: 100%;
  padding: 12px 16px;
  background: none;
  border: none;
  color: #e53e3e;
  cursor: pointer;
  transition: background 0.2s ease;
  
  &:hover {
    background: #fed7d7;
  }
`;

const MobileMenuButton = styled.button`
  display: none;
  background: none;
  border: none;
  font-size: 24px;
  color: #4a5568;
  cursor: pointer;
  
  @media (max-width: 768px) {
    display: block;
  }
`;

const NotificationBadge = styled.div`
  position: absolute;
  top: -5px;
  right: -5px;
  background: #e53e3e;
  color: white;
  border-radius: 50%;
  width: 18px;
  height: 18px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 10px;
  font-weight: 600;
`;

const Navbar = () => {
  const { user, logout, isAuthenticated } = useAuth();
  const navigate = useNavigate();
  const [isMenuOpen, setIsMenuOpen] = useState(false);
  const [isUserMenuOpen, setIsUserMenuOpen] = useState(false);

  const handleLogout = () => {
    logout();
    navigate('/login');
    setIsUserMenuOpen(false);
  };

  const toggleMenu = () => {
    setIsMenuOpen(!isMenuOpen);
  };

  const toggleUserMenu = () => {
    setIsUserMenuOpen(!isUserMenuOpen);
  };

  return (
    <NavbarContainer>
      <Logo to={isAuthenticated ? "/" : "/login"}>
        <LogoIcon>
          <FiMessageCircle />
        </LogoIcon>
        College Chatbot
      </Logo>

      {isAuthenticated && (
        <>
          <NavLinks isOpen={isMenuOpen}>
            <NavLink to="/" onClick={() => setIsMenuOpen(false)}>
              <FiHome />
              Dashboard
            </NavLink>
            <NavLink to="/chat" onClick={() => setIsMenuOpen(false)}>
              <FiMessageCircle />
              Chat
            </NavLink>
            <NavLink to="/portals" onClick={() => setIsMenuOpen(false)}>
              <FiSettings />
              Portals
            </NavLink>
            <NavLink to="/faq" onClick={() => setIsMenuOpen(false)}>
              <FiBell />
              FAQ
            </NavLink>
            {user?.is_admin && (
              <NavLink to="/admin" onClick={() => setIsMenuOpen(false)}>
                <FiSettings />
                Admin
              </NavLink>
            )}
          </NavLinks>

          <UserMenu>
            <UserButton onClick={toggleUserMenu}>
              <UserAvatar>
                {user?.name?.charAt(0) || 'U'}
              </UserAvatar>
              <span>{user?.name || 'User'}</span>
            </UserButton>

            {isUserMenuOpen && (
              <DropdownMenu
                initial={{ opacity: 0, y: -10 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, y: -10 }}
                transition={{ duration: 0.2 }}
              >
                <DropdownItem to="/profile" onClick={() => setIsUserMenuOpen(false)}>
                  <FiUser />
                  Profile
                </DropdownItem>
                <DropdownItem to="/notifications" onClick={() => setIsUserMenuOpen(false)}>
                  <FiBell />
                  Notifications
                </DropdownItem>
                <LogoutButton onClick={handleLogout}>
                  <FiLogOut />
                  Logout
                </LogoutButton>
              </DropdownMenu>
            )}
          </UserMenu>

          <MobileMenuButton onClick={toggleMenu}>
            {isMenuOpen ? <FiX /> : <FiMenu />}
          </MobileMenuButton>
        </>
      )}
    </NavbarContainer>
  );
};

export default Navbar;
