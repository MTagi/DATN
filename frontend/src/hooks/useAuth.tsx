import { createContext, useContext, useState, useEffect, ReactNode } from "react";
import { User, LoginRequest, RegisterRequest } from "@/types";
import { api, setTokens, clearAuthToken } from "@/lib/api";
import { useNavigate } from "react-router-dom";
import { toast } from "sonner";

interface AuthContextType {
  user: User | null;
  isLoading: boolean;
  isAuthenticated: boolean;
  login: (credentials: LoginRequest) => Promise<void>;
  register: (data: RegisterRequest) => Promise<void>;
  logout: () => void;
  loginWithGoogle: () => Promise<void>;
  refreshUser: () => Promise<User | null>;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const navigate = useNavigate();

  // Fetch current user on mount
  useEffect(() => {
    refreshUser();
  }, []);

  const refreshUser = async (): Promise<User | null> => {
    try {
      const token = localStorage.getItem("mm_token");
      if (!token) {
        setIsLoading(false);
        return null;
      }

      const currentUser = await api.getCurrentUser();
      setUser(currentUser);
      return currentUser;
    } catch (error) {
      console.error("Failed to fetch user:", error);
      clearAuthToken();
      setUser(null);
      if (error instanceof Error && error.message) {
        if (error.message.toLowerCase().includes("khóa")) {
          toast.error("Tài khoản đã bị khóa, liên hệ admin để được hỗ trợ.");
        }
      }
      return null;
    } finally {
      setIsLoading(false);
    }
  };

  const login = async (credentials: LoginRequest) => {
    try {
      const response = await api.login(credentials);
      setTokens(response.access_token, response.user);
      setUser(response.user);
      navigate("/dashboard");
      toast.success("Đăng nhập thành công!");
    } catch (error) {
      toast.error(error instanceof Error ? error.message : "Đăng nhập thất bại");
      throw error;
    }
  };

  const register = async (data: RegisterRequest) => {
    try {
      const response = await api.register({
        email: data.email,
        password: data.password,
        name: data.name,
        school: data.school,
        confirm_password: data.confirm_password,
      });
      setTokens(response.access_token, response.user);
      setUser(response.user);
      navigate("/dashboard");
      toast.success("Đăng ký thành công!");
    } catch (error) {
      toast.error(error instanceof Error ? error.message : "Đăng ký thất bại");
      throw error;
    }
  };

  const logout = async () => {
    try {
      api.logout();
    } catch (error) {
      console.error("Logout error", error);
    } finally {
      clearAuthToken();
      setUser(null);
      toast.success("Đã đăng xuất");
      navigate("/auth");
    }
  };

  const loginWithGoogle = async () => {
    try {
      await api.loginWithGoogle();
    } catch (error) {
      toast.error(error instanceof Error ? error.message : "Đăng nhập Google thất bại");
      throw error;
    }
  };

  return (
    <AuthContext.Provider
      value={{
        user,
        isLoading,
        isAuthenticated: !!user,
        login,
        register,
        logout,
        loginWithGoogle,
        refreshUser,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (context === undefined) {
    throw new Error("useAuth must be used within an AuthProvider");
  }
  return context;
}
