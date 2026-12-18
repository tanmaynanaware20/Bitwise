import React, { createContext, useContext, useEffect, useState } from 'react';
import { API_BASE_URL } from '../lib/api';

export interface UserProfile {
  id: string;
  email: string;
  fullName: string;
  referralCode: string;
  bitecoinBalance: number;
  macroTargets: {
    daily_calories: number;
    protein_g: number;
    carbs_g: number;
    fat_g: number;
  };
}

interface AuthContextType {
  user: UserProfile | null;
  token: string | null;
  isAuthenticated: boolean;
  isLoading: boolean;
  error: string | null;
  login: (email: string, password: string) => Promise<boolean>;
  signup: (fullName: string, email: string, password: string, referralCode?: string) => Promise<boolean>;
  updateUser: (updated: UserProfile) => void;
  refreshUser: () => Promise<void>;
  logout: () => void;
  clearError: () => void;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export const AuthProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [user, setUser] = useState<UserProfile | null>(() => {
    const saved = localStorage.getItem('bitewise_user');
    if (saved) {
      try {
        return JSON.parse(saved);
      } catch {
        return null;
      }
    }
    return null;
  });

  const [token, setToken] = useState<string | null>(() => localStorage.getItem('bitewise_token') || null);
  const [isLoading, setIsLoading] = useState<boolean>(false);
  const [error, setError] = useState<string | null>(null);

  const clearError = () => setError(null);

  const updateUser = (updated: UserProfile) => {
    setUser(updated);
    localStorage.setItem('bitewise_user', JSON.stringify(updated));
  };

  const refreshUser = async () => {
    const currentToken = localStorage.getItem('bitewise_token');
    if (!currentToken) return;
    try {
      const res = await fetch(`${API_BASE_URL}/api/v1/auth/me`, {
        headers: { Authorization: `Bearer ${currentToken}` },
      });
      if (res.status === 401) {
        logout();
        return;
      }
      const data = await res.json();
      if (res.ok && data.success && data.data) {
        updateUser(data.data);
      }
    } catch {
      // Keep cached user if backend is temporarily unreachable
    }
  };

  useEffect(() => {
    refreshUser();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const login = async (email: string, password: string): Promise<boolean> => {
    setIsLoading(true);
    setError(null);
    try {
      const res = await fetch(`${API_BASE_URL}/api/v1/auth/login`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email, password }),
      });

      const data = await res.json();

      if (!res.ok || !data.success) {
        setError(data.error?.message || 'Invalid login credentials');
        setIsLoading(false);
        return false;
      }

      setUser(data.data.user);
      setToken(data.data.token);
      localStorage.setItem('bitewise_token', data.data.token);
      localStorage.setItem('bitewise_user', JSON.stringify(data.data.user));
      setIsLoading(false);
      return true;
    } catch {
      setError('Unable to reach backend server on http://localhost:5000. Ensure the backend is running.');
      setIsLoading(false);
      return false;
    }
  };

  const signup = async (
    fullName: string,
    email: string,
    password: string,
    referralCode?: string
  ): Promise<boolean> => {
    setIsLoading(true);
    setError(null);
    try {
      const res = await fetch(`${API_BASE_URL}/api/v1/auth/signup`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ fullName, email, password, referralCode }),
      });

      const data = await res.json();

      if (!res.ok || !data.success) {
        setError(data.error?.message || 'Failed to create account');
        setIsLoading(false);
        return false;
      }

      setUser(data.data.user);
      setToken(data.data.token);
      localStorage.setItem('bitewise_token', data.data.token);
      localStorage.setItem('bitewise_user', JSON.stringify(data.data.user));
      setIsLoading(false);
      return true;
    } catch {
      setError('Unable to reach backend server on http://localhost:5000. Ensure the backend is running.');
      setIsLoading(false);
      return false;
    }
  };

  const logout = () => {
    setUser(null);
    setToken(null);
    localStorage.removeItem('bitewise_token');
    localStorage.removeItem('bitewise_user');
  };

  return (
    <AuthContext.Provider
      value={{
        user,
        token,
        isAuthenticated: !!user,
        isLoading,
        error,
        login,
        signup,
        updateUser,
        refreshUser,
        logout,
        clearError,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
};

// eslint-disable-next-line react-refresh/only-export-components
export const useAuth = () => {
  const context = useContext(AuthContext);
  if (!context) throw new Error('useAuth must be used within an AuthProvider');
  return context;
};
