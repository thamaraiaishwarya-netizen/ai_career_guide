import { createContext, useContext, useState, useEffect, useCallback } from "react";
import api from "../services/api";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(() => {
    try {
      const raw = localStorage.getItem("careerai_user");
      return raw ? JSON.parse(raw) : null;
    } catch {
      return null;
    }
  });
  const [profile, setProfile] = useState(null);
  const [loading, setLoading] = useState(true);

  const refreshAuth = useCallback(async () => {
    const token = localStorage.getItem("careerai_token");
    if (!token) {
      setUser(null);
      setProfile(null);
      setLoading(false);
      return;
    }
    try {
      const res = await api.get("/auth/profile");
      setUser(res.data.user);
      setProfile(res.data.profile || null);
      localStorage.setItem("careerai_user", JSON.stringify(res.data.user));
    } catch {
      localStorage.removeItem("careerai_token");
      localStorage.removeItem("careerai_user");
      setUser(null);
      setProfile(null);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    refreshAuth();
  }, [refreshAuth]);

  const login = async (email, password, role = "") => {
    const payload = { email, password };
    if (role) payload.role = role;
    const res = await api.post("/auth/login", payload);
    localStorage.setItem("careerai_token", res.data.token);
    localStorage.setItem("careerai_user", JSON.stringify(res.data.user));
    setUser(res.data.user);
    setProfile(res.data.profile || null);
    return res.data;
  };

  const register = async (formData) => {
    const res = await api.post("/auth/register", formData);
    localStorage.setItem("careerai_token", res.data.token);
    localStorage.setItem("careerai_user", JSON.stringify(res.data.user));
    setUser(res.data.user);
    setProfile(res.data.profile || null);
    return res.data;
  };

  const logout = async () => {
    try {
      await api.post("/auth/logout");
    } catch {
      // Ignore network errors on logout
    }
    localStorage.removeItem("careerai_token");
    localStorage.removeItem("careerai_user");
    setUser(null);
    setProfile(null);
  };

  return (
    <AuthContext.Provider
      value={{
        user,
        profile,
        setProfile,
        loading,
        isAuthenticated: Boolean(user),
        isAdmin: user?.role === "admin",
        login,
        register,
        logout,
        refreshAuth,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) {
    throw new Error("useAuth must be used inside AuthProvider");
  }
  return ctx;
}
