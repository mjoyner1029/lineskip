// App State
let currentUser = null;
let currentJobId = null;

// Page Navigation
function showPage(pageId, data = null) {
    // Hide all pages
    document.querySelectorAll('.page').forEach(page => {
        page.classList.remove('active');
    });

    // Show selected page
    const page = document.getElementById(pageId);
    if (page) {
        page.classList.add('active');

        // Pre-fill data if provided
        if (data && pageId === 'signup-page') {
            selectRole(data);
        }

        // Load data for app pages
        if (pageId === 'customer-app') {
            initCustomerApp();
        } else if (pageId === 'worker-app') {
            initWorkerApp();
        }
    }
}

// View Navigation
function showCustomerView(viewId) {
    document.querySelectorAll('#customer-app .content-view').forEach(view => {
        view.classList.remove('active');
    });
    document.querySelectorAll('#customer-app .menu-item').forEach(item => {
        item.classList.remove('active');
    });

    document.getElementById(`${viewId}-view`).classList.add('active');
    event.target.closest('.menu-item').classList.add('active');

    // Load data for specific views
    if (viewId === 'active') {
        loadActiveJobs();
    } else if (viewId === 'history') {
        loadJobHistory();
    }
}

function showWorkerView(viewId) {
    document.querySelectorAll('#worker-app .content-view').forEach(view => {
        view.classList.remove('active');
    });
    document.querySelectorAll('#worker-app .menu-item').forEach(item => {
        item.classList.remove('active');
    });

    document.getElementById(`${viewId}-view`).classList.add('active');
    event.target.closest('.menu-item').classList.add('active');

    // Load data for specific views
    if (viewId === 'available') {
        // User will click "Find Jobs" button
    } else if (viewId === 'current') {
        loadCurrentJob();
    } else if (viewId === 'history') {
        loadWorkerHistory();
    } else if (viewId === 'earnings') {
        loadWorkerEarnings();
    }
}

// Role Selection
function selectRole(role) {
    document.querySelectorAll('.role-btn').forEach(btn => {
        btn.classList.remove('active');
    });
    event.target.classList.add('active');
    document.getElementById('signup-role').value = role;
}

// Authentication
async function handleSignup(event) {
    event.preventDefault();

    const fullName = document.getElementById('signup-name').value;
    const email = document.getElementById('signup-email').value;
    const phone = document.getElementById('signup-phone').value;
    const password = document.getElementById('signup-password').value;
    const role = document.getElementById('signup-role').value;

    try {
        const response = await api.register(email, password, fullName, phone, role);

        if (response.success) {
            saveAuth(response.data.token, response.data.user);
            showAlert('Account created successfully!', 'success');

            // Redirect to appropriate app
            if (role === 'customer') {
                showPage('customer-app');
            } else {
                showPage('worker-app');
            }
        }
    } catch (error) {
        showAlert(error.message || 'Sign up failed. Please try again.', 'error');
    }
}

async function handleLogin(event) {
    event.preventDefault();

    const email = document.getElementById('login-email').value;
    const password = document.getElementById('login-password').value;

    try {
        const response = await api.login(email, password);

        if (response.success) {
            saveAuth(response.data.token, response.data.user);
            showAlert('Welcome back!', 'success');

            // Redirect to appropriate app
            if (response.data.user.role === 'customer') {
                showPage('customer-app');
            } else {
                showPage('worker-app');
            }
        }
    } catch (error) {
        showAlert(error.message || 'Login failed. Please check your credentials.', 'error');
    }
}

function logout() {
    clearAuth();
    showAlert('You have been logged out', 'info');
    showPage('landing-page');
}

// Customer App Functions
async function initCustomerApp() {
    const auth = getAuth();
    if (!auth) {
        showPage('login-page');
        return;
    }

    currentUser = auth.user;
    document.getElementById('customer-name').textContent = `Hi, ${currentUser.full_name.split(' ')[0]}`;
}

async function getEstimate() {
    const placeName = document.getElementById('place-name').value;
    const lineType = document.getElementById('line-type').value;
    const waitTime = parseInt(document.getElementById('wait-time').value);
    const isPriority = document.getElementById('is-priority').checked;

    if (!placeName || !waitTime) {
        showAlert('Please fill in place name and wait time', 'error');
        return;
    }

    const estimateResult = document.getElementById('estimate-result');
    showLoading(estimateResult);

    try {
        const response = await api.estimatePrice({
            line_type: lineType,
            estimated_wait_minutes: waitTime,
            distance_miles: 0,
            is_priority: isPriority
        });

        if (response.success) {
            const data = response.data;
            estimateResult.innerHTML = `
                <div class="estimate-details">
                    <div class="estimate-row">
                        <span>Base Pay</span>
                        <span>${formatCurrency(data.base_pay_cents)}</span>
                    </div>
                    <div class="estimate-row">
                        <span>Wait Time (${waitTime} min)</span>
                        <span>${formatCurrency(data.wait_time_cents)}</span>
                    </div>
                    ${data.priority_bonus_cents > 0 ? `
                        <div class="estimate-row">
                            <span>Priority Bonus</span>
                            <span>${formatCurrency(data.priority_bonus_cents)}</span>
                        </div>
                    ` : ''}
                    <div class="estimate-row">
                        <span>Platform Fee</span>
                        <span>${formatCurrency(data.platform_fee_cents)}</span>
                    </div>
                    <div class="estimate-row estimate-total">
                        <span>Total</span>
                        <span>${formatCurrency(data.total_amount_cents)}</span>
                    </div>
                </div>
            `;
        }
    } catch (error) {
        estimateResult.innerHTML = '<div class="estimate-loading">Error loading estimate</div>';
        showAlert(error.message || 'Failed to get estimate', 'error');
    }
}

async function handleJobRequest(event) {
    event.preventDefault();

    const jobData = {
        place_name: document.getElementById('place-name').value,
        address: document.getElementById('address').value,
        lat: parseFloat(document.getElementById('lat').value),
        lng: parseFloat(document.getElementById('lng').value),
        line_type: document.getElementById('line-type').value,
        estimated_wait_minutes: parseInt(document.getElementById('wait-time').value),
        description: document.getElementById('description').value || null,
        is_priority: document.getElementById('is-priority').checked,
        distance_miles: 0
    };

    try {
        const response = await api.createJob(jobData);

        if (response.success) {
            showAlert('Job created successfully! Finding a waiter for you...', 'success');
            document.getElementById('job-request-form').reset();
            document.getElementById('estimate-result').innerHTML = 
                '<div class="estimate-loading">Enter details to see estimate</div>';

            // Switch to active jobs view
            setTimeout(() => {
                showCustomerView('active');
            }, 1500);
        }
    } catch (error) {
        showAlert(error.message || 'Failed to create job', 'error');
    }
}

async function loadActiveJobs() {
    const container = document.getElementById('active-jobs-list');
    showLoading(container);

    try {
        // Get nearby jobs with very large radius to include user's own jobs
        const response = await api.getNearbyJobs(37.7749, -122.4194, 1000);

        if (response.success && response.data.length > 0) {
            container.innerHTML = response.data
                .filter(job => job.status === 'open' || job.status === 'accepted')
                .map(job => createJobCard(job, 'customer'))
                .join('');
        } else {
            showEmpty(container, 'No active jobs');
        }
    } catch (error) {
        showEmpty(container, 'Error loading jobs');
        console.error(error);
    }
}

async function loadJobHistory() {
    const container = document.getElementById('history-jobs-list');
    showLoading(container);

    try {
        const response = await api.getNearbyJobs(37.7749, -122.4194, 1000);

        if (response.success && response.data.length > 0) {
            const completedJobs = response.data.filter(job => 
                job.status === 'completed' || job.status === 'cancelled'
            );

            if (completedJobs.length > 0) {
                container.innerHTML = completedJobs
                    .map(job => createJobCard(job, 'customer'))
                    .join('');
            } else {
                showEmpty(container, 'No completed jobs yet');
            }
        } else {
            showEmpty(container, 'No completed jobs yet');
        }
    } catch (error) {
        showEmpty(container, 'Error loading history');
        console.error(error);
    }
}

// Worker App Functions
async function initWorkerApp() {
    const auth = getAuth();
    if (!auth) {
        showPage('login-page');
        return;
    }

    currentUser = auth.user;
    document.getElementById('worker-name').textContent = `Hi, ${currentUser.full_name.split(' ')[0]}`;

    // Load worker stats
    loadWorkerStats();
}

async function loadWorkerStats() {
    try {
        const response = await api.getWorkerStats();

        if (response.success) {
            const stats = response.data;
            document.getElementById('worker-earnings').textContent = 
                formatCurrency(stats.total_earnings_cents || 0);
            document.getElementById('worker-jobs').textContent = 
                stats.completed_jobs || 0;
            document.getElementById('worker-rating').textContent = 
                (stats.rating_avg || 5.0).toFixed(1);
        }
    } catch (error) {
        console.error('Failed to load worker stats:', error);
    }
}

async function loadNearbyJobs() {
    const lat = parseFloat(document.getElementById('worker-lat').value);
    const lng = parseFloat(document.getElementById('worker-lng').value);
    const container = document.getElementById('nearby-jobs-list');

    if (!lat || !lng) {
        showAlert('Please enter your location', 'error');
        return;
    }

    showLoading(container);

    try {
        const response = await api.getNearbyJobs(lat, lng, 25);

        if (response.success && response.data.length > 0) {
            const openJobs = response.data.filter(job => job.status === 'open');

            if (openJobs.length > 0) {
                container.innerHTML = openJobs
                    .map(job => createJobCard(job, 'worker'))
                    .join('');
            } else {
                showEmpty(container, 'No available jobs nearby');
            }
        } else {
            showEmpty(container, 'No available jobs nearby');
        }
    } catch (error) {
        showEmpty(container, 'Error loading jobs');
        showAlert(error.message || 'Failed to load jobs', 'error');
    }
}

async function acceptJobOffer(jobId) {
    try {
        const response = await api.acceptJob(jobId);

        if (response.success) {
            showAlert('Job accepted! Check Current Job for details.', 'success');
            currentJobId = jobId;
            loadNearbyJobs(); // Refresh list
            showWorkerView('current');
        }
    } catch (error) {
        showAlert(error.message || 'Failed to accept job', 'error');
    }
}

async function loadCurrentJob() {
    const container = document.getElementById('current-job-detail');

    if (!currentJobId) {
        showEmpty(container, 'No active job');
        return;
    }

    showLoading(container);

    try {
        const response = await api.getJob(currentJobId);

        if (response.success) {
            const job = response.data;
            container.innerHTML = `
                <div class="job-card">
                    ${createJobDetailHTML(job)}
                    <div class="job-actions">
                        ${job.status === 'accepted' ? `
                            <button class="btn-primary" onclick="checkInJob(${job.id})">
                                Check In at Location
                            </button>
                        ` : ''}
                        ${job.status === 'in_progress' ? `
                            <button class="btn-primary" onclick="notifyCustomerReady(${job.id})">
                                Notify Customer - They're Up!
                            </button>
                        ` : ''}
                        ${job.status === 'customer_notified' ? `
                            <button class="btn-primary" onclick="completeCurrentJob(${job.id})">
                                Complete Job
                            </button>
                        ` : ''}
                    </div>
                </div>
            `;
        }
    } catch (error) {
        showEmpty(container, 'Error loading job');
        console.error(error);
    }
}

async function checkInJob(jobId) {
    try {
        const response = await api.checkIn(jobId);

        if (response.success) {
            showAlert('Checked in successfully!', 'success');
            loadCurrentJob();
        }
    } catch (error) {
        showAlert(error.message || 'Check-in failed', 'error');
    }
}

async function notifyCustomerReady(jobId) {
    try {
        const response = await api.notifyReady(jobId);

        if (response.success) {
            showAlert('Customer notified!', 'success');
            loadCurrentJob();
        }
    } catch (error) {
        showAlert(error.message || 'Notification failed', 'error');
    }
}

async function completeCurrentJob(jobId) {
    try {
        const response = await api.completeJob(jobId);

        if (response.success) {
            showAlert('Job completed! Great work!', 'success');
            currentJobId = null;
            loadCurrentJob();
            loadWorkerStats();
        }
    } catch (error) {
        showAlert(error.message || 'Failed to complete job', 'error');
    }
}

async function loadWorkerHistory() {
    const container = document.getElementById('worker-history-list');
    showLoading(container);

    try {
        const response = await api.getNearbyJobs(37.7749, -122.4194, 1000);

        if (response.success && response.data.length > 0) {
            const completedJobs = response.data.filter(job => job.status === 'completed');

            if (completedJobs.length > 0) {
                container.innerHTML = completedJobs
                    .map(job => createJobCard(job, 'worker'))
                    .join('');
            } else {
                showEmpty(container, 'No completed jobs yet');
            }
        } else {
            showEmpty(container, 'No completed jobs yet');
        }
    } catch (error) {
        showEmpty(container, 'Error loading history');
        console.error(error);
    }
}

async function loadWorkerEarnings() {
    try {
        const response = await api.getWorkerEarnings();

        if (response.success) {
            const earnings = response.data;
            document.getElementById('total-earnings-amount').textContent = 
                formatCurrency(earnings.total_earnings_cents || 0);
            document.getElementById('this-week-earnings').textContent = 
                formatCurrency(earnings.this_week_cents || 0);
            document.getElementById('this-month-earnings').textContent = 
                formatCurrency(earnings.this_month_cents || 0);
        }
    } catch (error) {
        console.error('Failed to load earnings:', error);
    }
}

// UI Helper Functions
function createJobCard(job, userType) {
    return `
        <div class="job-card">
            <div class="job-header">
                <div>
                    <div class="job-title">${job.place_name}</div>
                    <div class="job-address">${job.address}</div>
                </div>
                <span class="job-badge ${getStatusBadgeClass(job.status)}">
                    ${job.status}
                </span>
            </div>
            <div class="job-details">
                <div class="job-detail-item">
                    <div class="detail-label">Wait Time</div>
                    <div class="detail-value">${job.estimated_wait_minutes} min</div>
                </div>
                <div class="job-detail-item">
                    <div class="detail-label">Line Type</div>
                    <div class="detail-value">${job.line_type}</div>
                </div>
                <div class="job-detail-item">
                    <div class="detail-label">${userType === 'worker' ? 'You Earn' : 'Total Cost'}</div>
                    <div class="detail-value">${formatCurrency(userType === 'worker' ? job.worker_payout_cents : job.total_amount_cents)}</div>
                </div>
                ${job.distance_km !== undefined ? `
                <div class="job-detail-item">
                    <div class="detail-label">Distance</div>
                    <div class="detail-value">${job.distance_miles?.toFixed(1) || '0.0'} mi</div>
                </div>
                ` : ''}
            </div>
            ${userType === 'worker' && job.status === 'open' ? `
                <div class="job-actions">
                    <button class="btn-primary" onclick="acceptJobOffer(${job.id})">
                        Accept Job - ${formatCurrency(job.worker_payout_cents)}
                    </button>
                </div>
            ` : ''}
        </div>
    `;
}

function createJobDetailHTML(job) {
    return `
        <div class="job-header">
            <div>
                <div class="job-title">${job.place_name}</div>
                <div class="job-address">${job.address}</div>
            </div>
            <span class="job-badge ${getStatusBadgeClass(job.status)}">
                ${job.status}
            </span>
        </div>
        <div class="job-details">
            <div class="job-detail-item">
                <div class="detail-label">Wait Time</div>
                <div class="detail-value">${job.estimated_wait_minutes} min</div>
            </div>
            <div class="job-detail-item">
                <div class="detail-label">Line Type</div>
                <div class="detail-value">${job.line_type}</div>
            </div>
            <div class="job-detail-item">
                <div class="detail-label">You Earn</div>
                <div class="detail-value">${formatCurrency(job.worker_payout_cents)}</div>
            </div>
        </div>
        ${job.description ? `
            <div class="job-notes">
                <strong>Instructions:</strong> ${job.description}
            </div>
        ` : ''}
        ${job.customer ? `
            <div class="customer-info">
                <h4>Customer</h4>
                <p>${job.customer.full_name}</p>
                <p>Rating: ${job.customer.rating_avg?.toFixed(1) || '5.0'} ⭐</p>
            </div>
        ` : ''}
    `;
}

// Initialize app on load
document.addEventListener('DOMContentLoaded', () => {
    // Check if user is already logged in
    const auth = getAuth();
    if (auth) {
        if (auth.role === 'customer') {
            showPage('customer-app');
        } else if (auth.role === 'worker') {
            showPage('worker-app');
        }
    } else {
        showPage('landing-page');
    }
});
