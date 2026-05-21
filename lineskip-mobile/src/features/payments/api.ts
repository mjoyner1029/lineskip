import apiClient from '../../services/apiClient';
import { ApiResponse, Payment, Earnings } from '../../types';

export const paymentsApi = {
  getHistory: (role: string) =>
    apiClient.get<ApiResponse<Payment[]>>('/payments/history', {
      params: { role },
    }),

  addTip: (jobId: number, tipCents: number) =>
    apiClient.post<ApiResponse<Payment>>('/payments/add-tip', {
      job_id: jobId,
      tip_cents: tipCents,
    }),
};

export const workerApi = {
  toggleAvailability: (isOnline?: boolean) =>
    apiClient.post<ApiResponse>('/worker/availability', {
      is_online: isOnline,
    }),

  updateLocation: (lat: number, lng: number) =>
    apiClient.post<ApiResponse>('/worker/location', { lat, lng }),

  getEarnings: () =>
    apiClient.get<ApiResponse<Earnings>>('/worker/earnings'),
};
