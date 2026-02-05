import type { ReactNode } from 'react';
import { createContext, useContext, useState, useEffect } from 'react';
import { authService } from '../services/auth';
import type { User } from '../types';

interface AuthContextType {
  user: User | null;
  isAuthenticated: boolean;
  isLoading: boolean;
  login: (userId: string, pin: string) => Promise<void>;
  register: (pin: string, defaultCurrency?: string) => Promise<string>;
  logout: () => void;
  changePin: (currentPin: string, newPin: string) => Promise<void>;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    const initAuth = async () => {
      if (authService.isAuthenticated()) {
        try {
          const userData = await authService.getMe();
          setUser(userData);
        } catch {
          authService.logout();
        }
      }
      setIsLoading(false);
    };
    initAuth();
  }, []);

  const login = async (userId: string, pin: string) => {
    await authService.login({ user_id: userId, pin });
    const userData = await authService.getMe();
    setUser(userData);
  };

  const register = async (pin: string, defaultCurrency = 'KRW'): Promise<string> => {
    const response = await authService.register({ pin, default_currency: defaultCurrency });
    return response.id;
  };

  const logout = () => {
    authService.logout();
    setUser(null);
  };

  const changePin = async (currentPin: string, newPin: string) => {
    await authService.changePin(currentPin, newPin);
  };

  return (
    <AuthContext.Provider
      value={{
        user,
        isAuthenticated: !!user,
        isLoading,
        login,
        register,
        logout,
        changePin,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

// eslint-disable-next-line react-refresh/only-export-components
export function useAuth() {
  const context = useContext(AuthContext);
  if (context === undefined) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
}
