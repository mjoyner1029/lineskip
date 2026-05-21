import apiClient from '../../services/apiClient';
import { ApiResponse, User, RegisterInput, LoginInput } from '../../types';

export const authApi = {
  register: (data: RegisterInput) =>
    apiClient.post<ApiResponse<{ token: string; user: User }>>('/auth/register', data),

  login: (data: LoginInput) =>
    apiClient.post<ApiResponse<{ token: string; user: User }>>('/auth/login', data),

  getMe: () =>
    apiClient.get<ApiResponse<User>>('/auth/me'),

  logout: () =>
    apiClient.post<ApiResponse>('/auth/logout'),
};
