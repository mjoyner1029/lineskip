# LineSkip Web Application

Modern web application for LineSkip - Skip the line, live your life.

## Features

### For Customers
- **Request Waiters**: Order someone to wait in line for you
- **Real-time Tracking**: Track your waiter's progress
- **Price Estimates**: See pricing before you book
- **Job History**: View all your past jobs
- **Payment Management**: Manage payment methods

### For Waiters
- **Find Jobs**: See available jobs near you
- **Earnings Dashboard**: Track your earnings in real-time
- **Job Management**: Accept, check-in, and complete jobs
- **Performance Stats**: View your ratings and completed jobs

## Quick Start

### Option 1: Use with Backend (Recommended)

1. Make sure the backend server is running:
   ```bash
   cd ../lineskip-backend
   PYTHONPATH=/Users/mjoyner/lineskip/lineskip-backend python -c "from src.app import create_app; from src.extensions import socketio; app = create_app(); socketio.run(app, debug=True, host='0.0.0.0', port=5000)"
   ```

2. Serve the web app (choose one):

   **Using Python (Recommended):**
   ```bash
   cd lineskip-web
   python3 -m http.server 8080
   ```

   **Using Node.js:**
   ```bash
   cd lineskip-web
   npx serve -l 8080
   ```

   **Using PHP:**
   ```bash
   cd lineskip-web
   php -S localhost:8080
   ```

3. Open your browser to: http://localhost:8080

### Option 2: Backend Serves Web App

The backend is configured to serve the web app at http://localhost:5000

Just visit http://localhost:5000 in your browser!

## Usage Guide

### Getting Started

1. **Sign Up**:
   - Click "Order a Waiter" (for customers) or "Become a Waiter" (for workers)
   - Fill in your details
   - Create your account

2. **For Customers**:
   - Go to "New Request"
   - Enter where you need someone to wait
   - Add job details (line type, wait time, etc.)
   - Get a price estimate
   - Submit your request
   - Track your waiter in "Active Jobs"

3. **For Waiters**:
   - Enter your location
   - Click "Find Jobs" to see available jobs nearby
   - Accept a job
   - Check in when you arrive
   - Notify customer when they're up
   - Complete the job and get paid

## Features

### Uber-Like Design
- Clean, modern interface inspired by Uber
- Mobile-responsive design
- Intuitive navigation
- Real-time updates

### Customer Portal
- **Dashboard**: See all active and past jobs
- **Request Form**: Easy job creation with price estimates
- **Tracking**: Monitor waiter progress
- **History**: Review completed jobs
- **Payment**: Manage payment methods

### Waiter Portal
- **Find Jobs**: Browse available jobs with distance/earnings
- **Current Job**: Manage your active job with status updates
- **Earnings**: Real-time earnings tracking
- **Stats**: Performance metrics and ratings
- **History**: Past jobs and earnings

### Smart Features
- **Dynamic Pricing**: Based on wait time, line type, distance, priority
- **Location-Based**: GPS-powered job matching
- **Real-Time**: Live updates for customers and waiters
- **Secure**: JWT token authentication
- **Responsive**: Works on desktop, tablet, and mobile

## Technology Stack

- **Frontend**: Vanilla JavaScript (no frameworks needed!)
- **Styling**: Custom CSS with Uber-inspired design system
- **Backend API**: Flask REST API
- **Authentication**: JWT tokens
- **Storage**: LocalStorage for session persistence

## API Integration

The web app connects to the backend API at `http://localhost:5000/api`

### Available Endpoints
- Auth: `/api/auth/register`, `/api/auth/login`, `/api/auth/me`
- Jobs: `/api/jobs`, `/api/jobs/nearby`, `/api/jobs/:id`
- Worker: `/api/worker/stats`, `/api/worker/earnings`
- Payments: `/api/payments/methods`

## Browser Support

- Chrome (recommended)
- Firefox
- Safari
- Edge

## Development

### File Structure
```
lineskip-web/
├── index.html          # Main HTML file
├── css/
│   └── styles.css      # Styling (Uber-inspired)
├── js/
│   ├── api.js          # API client and helpers
│   └── app.js          # Application logic
└── README.md           # This file
```

### Customization

#### Colors
Edit CSS variables in `css/styles.css`:
```css
:root {
    --primary-color: #000000;
    --accent-color: #06c167;
    /* ... */
}
```

#### API Endpoint
Edit in `js/api.js`:
```javascript
const API_BASE_URL = 'http://localhost:5000/api';
```

## Testing

### Test Accounts

Create test accounts using the signup flow:

**Customer:**
- Email: customer@lineskip.com
- Password: TestPass123!

**Waiter:**
- Email: waiter@lineskip.com
- Password: TestPass123!

### Test Flow

1. Sign up as customer → Create a job request
2. Sign up as waiter → Find and accept the job
3. Complete the workflow (check-in, notify, complete)
4. View earnings in waiter dashboard

## Production Deployment

### Environment Variables
Update `js/api.js` with production API URL:
```javascript
const API_BASE_URL = 'https://api.lineskip.com/api';
```

### Build (Optional)
The app works without a build step, but you can:
- Minify CSS/JS for production
- Add service worker for offline support
- Use a CDN for static assets

### Hosting Options
- **Vercel**: `vercel deploy`
- **Netlify**: Drag and drop the `lineskip-web` folder
- **AWS S3**: Static website hosting
- **GitHub Pages**: Free hosting for static sites

## Troubleshooting

### CORS Errors
Make sure backend CORS is enabled for your domain. The backend already has CORS enabled for all origins in development.

### API Connection Failed
1. Verify backend is running on port 5000
2. Check `API_BASE_URL` in `js/api.js`
3. Open browser console for error details

### Login Issues
1. Clear browser LocalStorage
2. Check backend database connection
3. Verify JWT tokens are being sent

## Future Enhancements

- [ ] Google Maps integration for location picking
- [ ] Real-time WebSocket notifications
- [ ] Push notifications
- [ ] Photo upload for verification
- [ ] In-app messaging
- [ ] Payment integration (Stripe)
- [ ] Social login (Google, Apple)

## Support

For issues or questions:
- Check the browser console for errors
- Verify backend is running
- Review API responses in Network tab

## License

Proprietary - LineSkip 2026
