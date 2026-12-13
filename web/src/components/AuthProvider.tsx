"use client";

import { createContext, useCallback, useContext, useEffect, useMemo, useState } from "react";

import {
  apiFetch,
  type RegisterIn,
  setUnauthorizedHandler,
  type TokenOut,
  tokenStore,
  type UserOut,
} from "@/lib/api";

type AuthState =
  | { status: "loading"; user: null }
  | { status: "authenticated"; user: UserOut }
  | { status: "anonymous"; user: null };

type AuthContextValue = AuthState & {
  login: (email: string, password: string) => Promise<void>;
  register: (data: RegisterIn) => Promise<void>;
  logout: () => void;
};

const AuthContext = createContext<AuthContextValue | null>(null);

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [state, setState] = useState<AuthState>({ status: "loading", user: null });

  const loadUser = useCallback(async () => {
    if (!tokenStore.get()) {
      setState({ status: "anonymous", user: null });
      return;
    }
    try {
      const user = await apiFetch<UserOut>("/auth/me");
      setState({ status: "authenticated", user });
    } catch {
      tokenStore.clear();
      setState({ status: "anonymous", user: null });
    }
  }, []);

  useEffect(() => {
    setUnauthorizedHandler(() => setState({ status: "anonymous", user: null }));
    // Restore the session from localStorage after hydration.
    // eslint-disable-next-line react-hooks/set-state-in-effect
    loadUser();
    return () => setUnauthorizedHandler(null);
  }, [loadUser]);

  const startSession = useCallback(
    async (token: TokenOut) => {
      tokenStore.set(token.access_token);
      await loadUser();
    },
    [loadUser],
  );

  const login = useCallback(
    async (email: string, password: string) => {
      const body = new URLSearchParams({ username: email, password });
      await startSession(await apiFetch<TokenOut>("/auth/login", { method: "POST", body }));
    },
    [startSession],
  );

  const register = useCallback(
    async (data: RegisterIn) => {
      const token = await apiFetch<TokenOut>("/auth/register", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(data),
      });
      await startSession(token);
    },
    [startSession],
  );

  const logout = useCallback(() => {
    tokenStore.clear();
    setState({ status: "anonymous", user: null });
  }, []);

  const value = useMemo(
    () => ({ ...state, login, register, logout }),
    [state, login, register, logout],
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth(): AuthContextValue {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth must be used inside <AuthProvider>");
  return ctx;
}
