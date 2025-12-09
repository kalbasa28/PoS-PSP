import { createContext, useContext, useState, useEffect, ReactNode } from 'react';
import type { Employee } from '../api/types';
import { getOrderReservationManagementSystemAPI } from '../api/generated';

interface AuthContextType {
  employee: Employee | null;
  token: string | null;
  login: (username: string, password: string) => Promise<void>;
  logout: () => Promise<void>;
  isAuthenticated: boolean;
  loading: boolean;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export const AuthProvider = ({ children }: { children: ReactNode }) => {
  const [employee, setEmployee] = useState<Employee | null>(null);
  const [token, setToken] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);

  const api = getOrderReservationManagementSystemAPI();

  useEffect(() => {
    const loadEmployee = async () => {
      const savedToken = localStorage.getItem('auth_token');
      const savedEmployee = localStorage.getItem('current_employee');
      
      if (savedToken && savedEmployee) {
        try {
          setToken(savedToken);
          setEmployee(JSON.parse(savedEmployee));
        } catch {
          localStorage.removeItem('auth_token');
          localStorage.removeItem('current_employee');
        }
      }
      setLoading(false);
    };
    loadEmployee();
  }, []);

  const login = async (username: string, password: string) => {
    const response = await api.login({ username, password });
    const { token: newToken, employee: newEmployee } = response.data;
    
    localStorage.setItem('auth_token', newToken);
    localStorage.setItem('current_employee', JSON.stringify(newEmployee));
    
    setToken(newToken);
    setEmployee(newEmployee);
  };

  const logout = async () => {
    try {
      await api.logout();
    } catch (error) {
      console.error('Logout error:', error);
    } finally {
      localStorage.removeItem('auth_token');
      localStorage.removeItem('current_employee');
      setToken(null);
      setEmployee(null);
    }
  };

  return (
    <AuthContext.Provider
      value={{
        employee,
        token,
        login,
        logout,
        isAuthenticated: !!token && !!employee,
        loading,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
};

export const useAuth = () => {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within AuthProvider');
  }
  return context;
};
