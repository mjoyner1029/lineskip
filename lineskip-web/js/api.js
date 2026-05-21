// API Configuration
const API_BASE_URL = 'http://localhost:5000/api';

// Storage keys
const STORAGE_KEYS = {
    TOKEN: 'lineskip_token',
    USER: 'lineskip_user',
    ROLE: 'lineskip_role'
};

// API Client
class APIClient {
    constructor(baseURL) {
        this.baseURL = baseURL;
    }

    getHeaders(includeAuth = false) {
        const headers = {
            'Content-Type': 'application/json'
        };

        if (includeAuth) {
            const token = localStorage.getItem(STORAGE_KEYS.TOKEN);
            if (token) {
                headers['Authorization'] = `Bearer ${token}`;
            }
        }

        return headers;
    }

    async request(endpoint, options = {}) {
        const url = `${this.baseURL}${endpoint}`;
        const config = {
            ...options,
            headers: this.getHeaders(options.auth)
        };

        try {
            const response = await fetch(url, config);
            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.message || 'Request failed');
            }

            return data;
        } catch (error) {
            console.error('API Error:', error);
            throw error;
        }
    }

    // Auth endpoints
    async register(email, password, fullName, phone, role) {
        return this.request('/auth/register', {
            method: 'POST',
            body: JSON.stringify({
                email,
                password,
                full_name: fullName,
                phone,
                role
            })
        });
    }

    async login(email, password) {
        return this.request('/auth/login', {
            method: 'POST',
            body: JSON.stringify({ email, password })
        });
    }

    async getMe() {
        return this.request('/auth/me', {
            method: 'GET',
            auth: true
        });
    }

    // Job endpoints
    async createJob(jobData) {
        return this.request('/jobs', {
            method: 'POST',
            auth: true,
            body: JSON.stringify(jobData)
        });
    }

    async getJob(jobId) {
        return this.request(`/jobs/${jobId}`, {
            method: 'GET',
            auth: true
        });
    }

    async getNearbyJobs(lat, lng, radius = 25) {
        return this.request(`/jobs/nearby?lat=${lat}&lng=${lng}&radius_km=${radius}`, {
            method: 'GET',
            auth: true
        });
    }

    async estimatePrice(jobData) {
        return this.request('/jobs/estimate', {
            method: 'POST',
            auth: true,
            body: JSON.stringify(jobData)
        });
    }

    async acceptJob(jobId) {
        return this.request(`/jobs/${jobId}/accept`, {
            method: 'POST',
            auth: true
        });
    }

    async checkIn(jobId) {
        return this.request(`/jobs/${jobId}/check-in`, {
            method: 'POST',
            auth: true
        });
    }

    async notifyReady(jobId) {
        return this.request(`/jobs/${jobId}/notify-ready`, {
            method: 'POST',
            auth: true
        });
    }

    async completeJob(jobId) {
        return this.request(`/jobs/${jobId}/complete`, {
            method: 'POST',
            auth: true
        });
    }

    async cancelJob(jobId) {
        return this.request(`/jobs/${jobId}/cancel`, {
            method: 'POST',
            auth: true
        });
    }

    // Worker endpoints
    async getWorkerProfile() {
        return this.request('/worker/profile', {
            method: 'GET',
            auth: true
        });
    }

    async getWorkerStats() {
        return this.request('/worker/stats', {
            method: 'GET',
            auth: true
        });
    }

    async getWorkerEarnings() {
        return this.request('/worker/earnings', {
            method: 'GET',
            auth: true
        });
    }

    // Payment endpoints
    async getPaymentMethods() {
        return this.request('/payments/methods', {
            method: 'GET',
            auth: true
        });
    }

    // Rating endpoints
    async rateJob(jobId, rating, comment) {
        return this.request(`/jobs/${jobId}/rate`, {
            method: 'POST',
            auth: true,
            body: JSON.stringify({ rating, comment })
        });
    }
}

// Initialize API client
const api = new APIClient(API_BASE_URL);

// Helper functions
function saveAuth(token, user) {
    localStorage.setItem(STORAGE_KEYS.TOKEN, token);
    localStorage.setItem(STORAGE_KEYS.USER, JSON.stringify(user));
    localStorage.setItem(STORAGE_KEYS.ROLE, user.role);
}

function clearAuth() {
    localStorage.removeItem(STORAGE_KEYS.TOKEN);
    localStorage.removeItem(STORAGE_KEYS.USER);
    localStorage.removeItem(STORAGE_KEYS.ROLE);
}

function getAuth() {
    const token = localStorage.getItem(STORAGE_KEYS.TOKEN);
    const user = localStorage.getItem(STORAGE_KEYS.USER);
    const role = localStorage.getItem(STORAGE_KEYS.ROLE);

    if (!token || !user) {
        return null;
    }

    return {
        token,
        user: JSON.parse(user),
        role
    };
}

function isAuthenticated() {
    return getAuth() !== null;
}

function formatCurrency(cents) {
    return `$${(cents / 100).toFixed(2)}`;
}

function formatDate(dateString) {
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', {
        year: 'numeric',
        month: 'short',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
    });
}

function getStatusBadgeClass(status) {
    const statusMap = {
        'open': 'badge-open',
        'accepted': 'badge-accepted',
        'in_progress': 'badge-accepted',
        'completed': 'badge-completed',
        'cancelled': 'badge-completed'
    };
    return statusMap[status] || 'badge-open';
}

function showAlert(message, type = 'info') {
    const alertDiv = document.createElement('div');
    alertDiv.className = `alert alert-${type}`;
    alertDiv.textContent = message;

    const container = document.querySelector('.main-content') || document.body;
    container.insertBefore(alertDiv, container.firstChild);

    setTimeout(() => {
        alertDiv.remove();
    }, 5000);
}

function showLoading(element) {
    element.innerHTML = '<div class="spinner"></div>';
}

function showEmpty(element, message = 'No items found') {
    element.innerHTML = `<div class="empty-state">${message}</div>`;
}
