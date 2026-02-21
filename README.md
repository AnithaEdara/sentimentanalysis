# Sentiment Analysis App with Role-Based Access

A full-stack sentiment analysis application with JWT authentication, role-based dashboards (customer & admin), and real-time sentiment tracking.

## Architecture

- **Backend**: Flask (Python)
- **Frontend**: React + Vite
- **Database**: SQLite
- **Authentication**: JWT (PyJWT)
- **ML Model**: scikit-learn (optional; app runs without it)

## Features

### Customer
- Sign up / Login
- Analyze messages and get sentiment predictions
- View personal message history (scrollable)
- See sentiment distribution (pie chart)
- Auto-redirects to "My Dashboard" after login

### Admin
- Login with admin credentials
- View all messages from all customers
- See aggregated analytics:
  - Total cases, resolved, pending
  - Sentiment distribution (pie chart)
  - Resolved vs Pending (bar chart)
- Update message status (Pending → Resolved)
- Auto-redirects to "Admin Dashboard" after login

## Setup

### Prerequisites
- Python 3.8+
- Node.js 16+
- npm

### Backend Setup

```bash
cd backend
pip install PyJWT Flask Flask-Cors werkzeug
python app.py
```

The backend runs on **http://localhost:5000**

### Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

The frontend runs on **http://localhost:5173**

## Quick Start

### 1. Run Backend
```bash
python backend/app.py
```

### 2. Run Frontend
```bash
cd frontend
npm run dev
```

### 3. Access the App
Open your browser and go to: **http://localhost:5173**

### 4. Demo Credentials

**Customer Account:**
- Username: `demo_customer`
- Password: `custpass`

**Admin Account:**
- Username: `demo_admin`
- Password: `adminpass`

## API Endpoints

### Authentication
- `POST /register` - Register a new user (customer or admin)
- `POST /login` - Login and get JWT token

### Customer APIs
- `POST /predict` - Analyze a message and get sentiment
  - Requires: `Authorization: Bearer <token>`
  - Body: `{ "message": "text" }`
- `GET /my-history` - Get user's message history
  - Requires: `Authorization: Bearer <token>`
- `GET /my-stats` - Get user's stats
  - Requires: `Authorization: Bearer <token>`

### Admin APIs
- `GET /admin-dashboard` - Get aggregated dashboard data
  - Requires: `Authorization: Bearer <admin-token>`
- `GET /history` - Get all messages
  - Requires: `Authorization: Bearer <admin-token>`
- `PUT /update-status/<id>` - Update message status
  - Requires: `Authorization: Bearer <admin-token>`
  - Body: `{ "status": "Pending" | "Resolved" }`

## Database Schema

### Users Table
- `id` (int, primary key)
- `username` (string, unique)
- `password_hash` (string)
- `role` (string: "customer" or "admin")

### Messages Table
- `id` (int, primary key)
- `message` (text)
- `sentiment` (string: "Positive", "Negative", "Neutral")
- `timestamp` (datetime)
- `user_id` (int, foreign key)
- `status` (string: "Pending" or "Resolved")

## JWT Token Format

```json
{
  "sub": "3",          // user_id (as string)
  "role": "customer",  // "customer" or "admin"
  "username": "demo_customer",
  "exp": 1771736150    // expiration timestamp
}
```

## Frontend Components

- `App.jsx` - Main app with role-based routing
- `Login.jsx` - Sign up / Sign in form
- `SentimentForm.jsx` - Message input and prediction
- `SentimentDashboard.jsx` - Customer history & stats with pie chart
- `MyDashboard.jsx` - Alternative customer dashboard
- `AdminDashboard.jsx` - Admin analytics with Recharts
- `api.js` - Axios-based API client with JWT interceptor

## Troubleshooting

### scikit-learn Installation Error (Windows)
If you see "Microsoft Visual C++ 14.0 or greater is required":
1. Download [Visual Studio Community](https://visualstudio.microsoft.com/vs/)
2. Install with "C++ development tools", OR
3. Use Anaconda:
   ```bash
   conda install scikit-learn
   ```

### Jupyter Notebook (Optional)
If you want to train or debug the model:
```bash
jupyter notebook
```
Open and run the notebooks in the `backend/` folder.

### Port Already in Use
If port 5000 or 5173 is in use:
```bash
# Windows - find and kill process using port 5000
netstat -ano | findstr :5000
taskkill /PID <PID> /F
```

## Testing

### Backend Full Flow Test
```bash
python backend/test_full_flow.py
```

This test:
1. Logs in as customer
2. Submits a prediction
3. Fetches user's history
4. Logs in as admin
5. Fetches admin dashboard

## Development

### Vite Dev Mode
The frontend auto-reloads on file changes:
```bash
npm run dev
```

### Flask Debug Mode
The backend auto-reloads on file changes (debug=True in app.py).

### Build Frontend for Production
```bash
cd frontend
npm run build
```

Output is in `frontend/dist/`.

## Notes

- JWT token is stored in `localStorage` under key `token`
- Role is stored under key `role`
- Username is stored under key `username`
- All customer APIs require a valid JWT token in the `Authorization` header
- Admin APIs require both a valid JWT token AND the token's role must be "admin"
- Messages are stored with `status="Pending"` by default and can be updated to "Resolved" by admin

## License
MIT
