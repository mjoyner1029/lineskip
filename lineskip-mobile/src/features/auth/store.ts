import { create } from 'zustand';
import * as SecureStore from 'expo-secure-store';
import { User, RegisterInput, LoginInput } from '../../types';
import { authApi } from './api';

interface AuthState {
  user: User | null;
  token: string | null;
  isLoading: boolean;
  isAuthenticated: boolean;

  register: (data: RegisterInput) => Promise<void>;
  login: (data: LoginInput) => Promise<void>;
  logout: () => Promise<void>;
  loadStoredAuth: () => Promise<void>;
  setUser: (user: User) => void;
}

export const useAuthStore = create<AuthState>((set, get) => ({
  user: null,
  token: null,
  isLoading: true,
  isAuthenticated: false,

  register: async (data: RegisterInput) => {
    const res = await authApi.register(data);
    const { token, user } = res.data.data!;
    await SecureStore.setItemAsync('auth_token', token);
    set({ user, token, isAuthenticated: true });
  },

  login: async (data: LoginInput) => {
    const res = await authApi.login(data);
    const { token, user } = res.data.data!;
    await SecureStore.setItemAsync('auth_token', token);
    set({ user, token, isAuthenticated: true });
  },

  logout: async () => {
    try {
      await authApi.logout();
    } catch {}
    await SecureStore.deleteItemAsync('auth_token');
    set({ user: null, token: null, isAuthenticated: false });
  },

  loadStoredAuth: async () => {
    try {
      const token = await SecureStore.getItemAsync('auth_token');
      if (token) {
        const res = await authApi.getMe();
        set({
          user: res.data.data!,
          token,
          isAuthenticated: true,
          isLoading: false,
        });
      } else {
        set({ isLoading: false });
      }
    } catch {
      await SecureStore.deleteItemAsync('auth_token');
      set({ isLoading: false, isAuthenticated: false });
    }
  },

  setUser: (user: User) => set({ user }),
}));
