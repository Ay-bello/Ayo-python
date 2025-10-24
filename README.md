# BookIt API

A production-ready REST API for a bookings platform built with FastAPI. Users can browse services, make bookings, and leave reviews. Admins can manage users, services, and bookings.

## Architecture & Design Decisions

### Database Choice: PostgreSQL

**Chosen: PostgreSQL over MongoDB**

**Justification:**
- **ACID Compliance**: Critical for booking conflicts and financial transactions
- **Relational Integrity**: Perfect for the interconnected nature of users, services, bookings, and reviews
- **Complex Queries**: Booking conflict detection requires sophisticated time-based queries
- **Mature Ecosystem**: Excellent tooling with SQLAlchemy and Alembic for migrations
- **Scalability**: Proven performance for high-concurrency booking systems

### Architecture Overview

```
├── app/
│   ├── api/v1/          
│   ├── core/            
│   ├── db/              
│   ├── models/          
│   ├── schemas/         
│   ├── services/        
│   └── utils/           
├── tests/               
├── alembic/             # Database migrations
└── deployment files
```

**Key Design Principles:**
- **Modular Architecture**: Clean separation between routes, services, and data access
- **Schema Validation**: Pydantic for request/response validation at API boundaries
- **Business Logic Separation**: Service layer handles all business rules and validation

## Features

### ✅ Authentication & Authorization
- JWT-based authentication with access and refresh tokens
- bcrypt password hashing
- Role-based access control (user/admin)
- Proper HTTP status codes (401 for unauthenticated, 403 for unauthorized)

### ✅ Core Entities & Endpoints

**Authentication**
- `POST /auth/register` - User registration
- `POST /auth/login` - Login with JWT tokens
- `POST /auth/refresh` - Refresh access token
- `POST /auth/logout` - Logout

**Users**
- `GET /me` - Get current user profile
- `PATCH /me` - Update profile

**Services** (Public read, admin manage)
- `GET /services` - List services with filtering (`q`, `price_min`, `price_max`, `active`)
- `GET /services/{id}` - Get service details
- `GET /services/{id}/reviews` - Get service reviews
- `POST /services` - Create service (admin only)
- `PATCH /services/{id}` - Update service (admin only)
- `DELETE /services/{id}` - Delete service (admin only)

**Bookings**
- `POST /bookings` - Create booking with conflict detection
- `GET /bookings` - List bookings (filtered by user role)
- `GET /bookings/{id}` - Get booking details
- `PATCH /bookings/{id}` - Update booking (reschedule/cancel/status)
- `DELETE /bookings/{id}` - Delete booking

**Reviews**
- `POST /reviews` - Create review (completed bookings only, one per booking)
- `PATCH /reviews/{id}` - Update review
- `DELETE /reviews/{id}` - Delete review

### ✅ Advanced Features
- **Booking Conflict Prevention**: Returns 409 Conflict for overlapping time slots
- **Smart Filtering**: Services can be filtered by price range, search query, and active status
- **Role-based Permissions**: Users can only access their own data, admins can manage everything
- **Data Validation**: Both Pydantic schemas and database constraints

## Installation & Setup

### Prerequisites
- Python 3.12
- PostgreSQL 15+
- Git

### Local Development

1. **Clone the repository**
```bash
git clone <repository-url>
cd bookit-api
```

2. **Create virtual environment**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\\Scripts\\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Set up environment variables**
```bash
cp .env.example .env
```

5. **Run the application**
```bash
python run.py
```

The API will be available at `http://localhost:8000`
- Swagger docs: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

### Docker Deployment

```bash
# Start with Docker Compose
docker-compose up -d

# Or build and run manually
docker build -t bookit-api .
docker run -p 8000:8000 bookit-api
```

## Environment Variables

| Variable | Description | Default | Required |
|----------|-------------|---------|----------|
| `DATABASE_URL` | PostgreSQL connection string | - | Yes |
| `SECRET_KEY` | JWT secret key | - | Yes |
| `ALGORITHM` | JWT algorithm | HS256 | No |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Access token lifetime | 30 | No |
| `REFRESH_TOKEN_EXPIRE_DAYS` | Refresh token lifetime | 7 | No |
| `DEBUG` | Enable debug mode | False | No |
| `HOST` | Server host | 0.0.0.0 | No |
| `PORT` | Server port | 8000 | No |
| `LOG_LEVEL` | Logging level | INFO | No |

### Example .env file
```env
DATABASE_URL=postgresql://username:password@localhost/bookit_db
SECRET_KEY=your-super-secret-key-change-this-in-production
DEBUG=true
LOG_LEVEL=DEBUG
```

## Testing

Run the comprehensive test suite:

```bash
# Install test dependencies (included in requirements.txt)
pip install pytest pytest-asyncio httpx

# Run all tests
pytest

# Run with coverage
pytest --cov=app tests/

# Run specific test categories
pytest -m "not slow"  # Skip slow tests
pytest tests/test_auth.py  # Run auth tests only
```

### Test Coverage
- ✅ Authentication flows (register/login/refresh/401/403 paths)
- ✅ Booking conflict detection logic
- ✅ Role-based permissions (user vs admin)
- ✅ Happy and unhappy paths with proper status codes
- ✅ Data validation and business logic

## API Documentation

### Authentication Flow
1. Register: `POST /auth/register`
2. Login: `POST /auth/login` → Receive access_token + refresh_token
3. Protected requests: Include `Authorization: Bearer <access_token>`
4. Refresh when needed: `POST /auth/refresh`

### Booking Conflict Detection
The system prevents double-bookings by checking for time overlaps:
- Returns `409 Conflict` if any existing booking overlaps with the requested time
- Checks against confirmed and pending bookings
- Allows updates to the same booking without conflicts

### Role-Based Access
- **Users**: Can manage their own bookings and reviews
- **Admins**: Can manage all services, view all bookings, change booking status

## Deployment

### Production Deployment (PipeOps)

1. **Prepare environment variables** for production
2. **Deploy using Docker**:
```bash
# Build production image
docker build -t bookit-api:production .
```

3. **Run database migrations** on first deployment:
```bash
alembic upgrade head
```

### Production URLs
- **Base URL**: `https://your-production-domain.com`
- **API Docs**: `https://your-production-domain.com/docs`
- **Health Check**: `https://your-production-domain.com/health`

## Project Structure

```
bookit-api/
├── app/
│   ├── api/v1/
│   │   ├── auth.py          # Authentication endpoints
│   │   ├── users.py         # User management
│   │   ├── services.py      # Service management
│   │   ├── bookings.py      # Booking management
│   │   ├── reviews.py       # Review management
│   │   └── router.py        # Main API router
│   ├── core/
│   │   ├── config.py        # Configuration management
│   │   ├── security.py      # JWT & password handling
│   │   └── deps.py          # FastAPI dependencies
│   ├── db/
│   │   └── database.py      # Database connection
│   ├── models/              # SQLAlchemy models
│   ├── schemas/             # Pydantic schemas
│   ├── services/            # Business logic layer
│   └── main.py              # FastAPI application
├── tests/                   # Comprehensive test suite
├── alembic/                 # Database migrations
├── Dockerfile              # Container configuration
├── docker-compose.yml      # Local development stack
├── requirements.txt        # Python dependencies
└── README.md              # This file
```

## Security Features

- ✅ JWT authentication with secure token handling
- ✅ bcrypt password hashing (cost factor 12)
- ✅ Input validation with Pydantic
- ✅ SQL injection prevention via SQLAlchemy ORM
- ✅ Role-based authorization
- ✅ Request logging for security monitoring

## License

MIT License - see LICENSE file for details.