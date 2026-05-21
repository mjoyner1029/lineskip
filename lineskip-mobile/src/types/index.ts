// ---- User ----
export interface User {
  id: number;
  full_name: string;
  email: string;
  phone: string;
  role: 'customer' | 'worker' | 'both';
  profile_photo_url: string | null;
  rating_avg: number;
  rating_count: number;
  is_active: boolean;
  created_at: string;
}

export interface PublicUser {
  id: number;
  full_name: string;
  profile_photo_url: string | null;
  rating_avg: number;
  rating_count: number;
}

// ---- Worker ----
export interface WorkerProfile {
  id: number;
  user_id: number;
  is_online: boolean;
  is_verified: boolean;
  background_status: 'pending' | 'approved' | 'rejected';
  current_lat: number | null;
  current_lng: number | null;
  last_location_at: string | null;
  created_at: string;
}

// ---- Job ----
export type JobStatus =
  | 'open'
  | 'accepted'
  | 'en_route'
  | 'checked_in'
  | 'in_line'
  | 'handoff_ready'
  | 'completed'
  | 'cancelled'
  | 'disputed';

export type LineType = 'dmv' | 'restaurant' | 'event' | 'retail' | 'other';

export interface Job {
  id: number;
  customer_id: number;
  worker_id: number | null;
  title: string | null;
  line_type: LineType;
  place_name: string;
  address: string;
  lat: number;
  lng: number;
  notes: string | null;
  estimated_wait_minutes: number | null;
  customer_arrival_eta_minutes: number | null;
  worker_payout_cents: number;
  platform_fee_cents: number;
  total_amount_cents: number;
  time_of_day_label: string | null;
  is_priority: boolean;
  distance_bonus_cents: number;
  status: JobStatus;
  created_at: string;
  accepted_at: string | null;
  checked_in_at: string | null;
  completed_at: string | null;
  cancelled_at: string | null;
  worker?: PublicUser;
  customer?: PublicUser;
}

export interface NearbyJob {
  id: number;
  place_name: string;
  address: string;
  lat: number;
  lng: number;
  line_type: LineType;
  notes: string | null;
  estimated_wait_minutes: number | null;
  worker_payout_cents: number;
  is_priority: boolean;
  status: string;
  created_at: string;
  distance_km: number;
  distance_miles: number;
}

// ---- Job Update ----
export type UpdateType = 'checkin' | 'progress' | 'photo' | 'location' | 'status' | 'note';

export interface JobUpdate {
  id: number;
  job_id: number;
  user_id: number;
  update_type: UpdateType;
  note: string | null;
  photo_url: string | null;
  lat: number | null;
  lng: number | null;
  created_at: string;
}

// ---- Payment ----
export type PaymentStatus = 'pending' | 'authorized' | 'captured' | 'refunded' | 'failed';

export interface Payment {
  id: number;
  job_id: number;
  customer_id: number;
  worker_id: number | null;
  stripe_payment_intent_id: string | null;
  subtotal_cents: number;
  platform_fee_cents: number;
  tip_cents: number;
  total_cents: number;
  status: PaymentStatus;
  authorized_at: string | null;
  captured_at: string | null;
  refunded_at: string | null;
  created_at: string;
}

// ---- Rating ----
export interface Rating {
  id: number;
  job_id: number;
  rater_id: number;
  rated_user_id: number;
  stars: number;
  review: string | null;
  created_at: string;
}

// ---- Earnings ----
export interface Earnings {
  total_earned_cents: number;
  pending_payout_cents: number;
  tips_earned_cents: number;
  completed_jobs_count: number;
}

// ---- API Response ----
export interface ApiResponse<T = any> {
  success: boolean;
  message: string;
  data?: T;
  errors?: Record<string, string>;
}

// ---- Create Job Input ----
export interface CreateJobInput {
  place_name: string;
  address: string;
  lat: number;
  lng: number;
  line_type: LineType;
  notes?: string;
  estimated_wait_minutes?: number;
  customer_arrival_eta_minutes?: number;
  is_priority?: boolean;
}

// ---- Price Estimate ----
export interface PriceBreakdownItem {
  label: string;
  cents: number;
}

export interface PriceEstimate {
  worker_payout_cents: number;
  platform_fee_cents: number;
  total_cents: number;
  breakdown: PriceBreakdownItem[];
  time_of_day_label: string;
  time_of_day_multiplier: number;
  is_priority: boolean;
  distance_bonus_cents: number;
}

// ---- Auth Input ----
export interface RegisterInput {
  full_name: string;
  email: string;
  phone: string;
  password: string;
  role: 'customer' | 'worker' | 'both';
}

export interface LoginInput {
  email: string;
  password: string;
}
