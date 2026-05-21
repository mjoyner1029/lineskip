import { create } from 'zustand';
import { Job, NearbyJob, JobUpdate, CreateJobInput } from '../../types';
import { jobsApi } from './api';

interface JobsState {
  // Job feed
  nearbyJobs: NearbyJob[];
  isLoadingNearby: boolean;

  // Active job
  activeJob: Job | null;
  isLoadingJob: boolean;

  // Job updates
  jobUpdates: JobUpdate[];

  // History
  customerHistory: Job[];
  workerHistory: Job[];

  // Actions
  fetchNearbyJobs: (lat: number, lng: number) => Promise<void>;
  createJob: (data: CreateJobInput) => Promise<Job>;
  fetchJob: (jobId: number) => Promise<void>;
  acceptJob: (jobId: number) => Promise<void>;
  cancelJob: (jobId: number) => Promise<void>;
  markHandoffReady: (jobId: number) => Promise<void>;
  confirmComplete: (jobId: number) => Promise<void>;
  checkin: (jobId: number, lat: number, lng: number, photoUrl?: string) => Promise<void>;
  sendUpdate: (jobId: number, updateType: string, note?: string, photoUrl?: string) => Promise<void>;
  fetchUpdates: (jobId: number) => Promise<void>;
  fetchHistory: (role: string) => Promise<void>;
  rateJob: (jobId: number, stars: number, review?: string) => Promise<void>;
  setActiveJob: (job: Job | null) => void;
  clearActiveJob: () => void;
}

export const useJobsStore = create<JobsState>((set, get) => ({
  nearbyJobs: [],
  isLoadingNearby: false,
  activeJob: null,
  isLoadingJob: false,
  jobUpdates: [],
  customerHistory: [],
  workerHistory: [],

  fetchNearbyJobs: async (lat, lng) => {
    set({ isLoadingNearby: true });
    try {
      const res = await jobsApi.getNearby(lat, lng);
      set({ nearbyJobs: res.data.data || [] });
    } finally {
      set({ isLoadingNearby: false });
    }
  },

  createJob: async (data) => {
    const res = await jobsApi.create(data);
    const job = res.data.data!;
    set({ activeJob: job });
    return job;
  },

  fetchJob: async (jobId) => {
    set({ isLoadingJob: true });
    try {
      const res = await jobsApi.getById(jobId);
      set({ activeJob: res.data.data! });
    } finally {
      set({ isLoadingJob: false });
    }
  },

  acceptJob: async (jobId) => {
    const res = await jobsApi.accept(jobId);
    set({ activeJob: res.data.data! });
  },

  cancelJob: async (jobId) => {
    const res = await jobsApi.cancel(jobId);
    set({ activeJob: res.data.data! });
  },

  markHandoffReady: async (jobId) => {
    const res = await jobsApi.markHandoffReady(jobId);
    set({ activeJob: res.data.data! });
  },

  confirmComplete: async (jobId) => {
    const res = await jobsApi.confirmComplete(jobId);
    set({ activeJob: res.data.data! });
  },

  checkin: async (jobId, lat, lng, photoUrl) => {
    await jobsApi.checkin(jobId, { lat, lng, photo_url: photoUrl });
    // Refresh job
    await get().fetchJob(jobId);
  },

  sendUpdate: async (jobId, updateType, note, photoUrl) => {
    await jobsApi.createUpdate(jobId, {
      update_type: updateType,
      note,
      photo_url: photoUrl,
    });
    await get().fetchUpdates(jobId);
  },

  fetchUpdates: async (jobId) => {
    const res = await jobsApi.getUpdates(jobId);
    set({ jobUpdates: res.data.data || [] });
  },

  fetchHistory: async (role) => {
    const res = await jobsApi.getHistory(role);
    const jobs = res.data.data || [];
    if (role === 'customer') {
      set({ customerHistory: jobs });
    } else {
      set({ workerHistory: jobs });
    }
  },

  rateJob: async (jobId, stars, review) => {
    await jobsApi.rate(jobId, { stars, review });
  },

  setActiveJob: (job) => set({ activeJob: job }),
  clearActiveJob: () => set({ activeJob: null, jobUpdates: [] }),
}));
