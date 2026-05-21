import apiClient from '../../services/apiClient';
import { ApiResponse, Job, NearbyJob, CreateJobInput, JobUpdate, PriceEstimate, LineType } from '../../types';

export const jobsApi = {
  /** Get a price estimate before creating a job */
  estimate: (
    line_type: LineType,
    estimated_wait_minutes: number,
    distance_miles: number = 0,
    is_priority: boolean = false,
  ) =>
    apiClient.post<ApiResponse<PriceEstimate>>('/jobs/estimate', {
      line_type,
      estimated_wait_minutes,
      distance_miles,
      is_priority,
    }),

  create: (data: CreateJobInput) =>
    apiClient.post<ApiResponse<Job>>('/jobs', data),

  getNearby: (lat: number, lng: number, radiusKm?: number) =>
    apiClient.get<ApiResponse<NearbyJob[]>>('/jobs/nearby', {
      params: { lat, lng, radius_km: radiusKm },
    }),

  getById: (jobId: number) =>
    apiClient.get<ApiResponse<Job>>(`/jobs/${jobId}`),

  accept: (jobId: number) =>
    apiClient.post<ApiResponse<Job>>(`/jobs/${jobId}/accept`),

  cancel: (jobId: number) =>
    apiClient.post<ApiResponse<Job>>(`/jobs/${jobId}/cancel`),

  markHandoffReady: (jobId: number) =>
    apiClient.post<ApiResponse<Job>>(`/jobs/${jobId}/mark-handoff-ready`),

  confirmComplete: (jobId: number) =>
    apiClient.post<ApiResponse<Job>>(`/jobs/${jobId}/confirm-complete`),

  getHistory: (role: string, status?: string) =>
    apiClient.get<ApiResponse<Job[]>>('/jobs/history', {
      params: { role, status },
    }),

  // Tracking
  checkin: (jobId: number, data: { lat: number; lng: number; photo_url?: string }) =>
    apiClient.post<ApiResponse<JobUpdate>>(`/jobs/${jobId}/checkin`, data),

  updateLocation: (jobId: number, data: { lat: number; lng: number }) =>
    apiClient.post<ApiResponse<JobUpdate>>(`/jobs/${jobId}/location`, data),

  createUpdate: (
    jobId: number,
    data: { update_type: string; note?: string; photo_url?: string; lat?: number; lng?: number }
  ) => apiClient.post<ApiResponse<JobUpdate>>(`/jobs/${jobId}/update`, data),

  getUpdates: (jobId: number) =>
    apiClient.get<ApiResponse<JobUpdate[]>>(`/jobs/${jobId}/updates`),

  rate: (jobId: number, data: { stars: number; review?: string }) =>
    apiClient.post<ApiResponse>(`/jobs/${jobId}/rate`, data),
};
