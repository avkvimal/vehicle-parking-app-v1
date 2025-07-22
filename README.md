# Thānundi - A Vehicle Parking Management System (Vehicle Parking App V1)

## Overview

This is a Flask-based vehicle parking management system called "Thānundi" that handles multi-user parking lot operations. The application supports two types of users: administrators who manage parking lots and regular users who book parking spots. The system is built with Flask, uses SQLite for data storage, and provides a web interface for all operations.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Backend Architecture
- **Framework**: Flask web framework with Python
- **Database**: SQLite with SQLAlchemy ORM
- **Session Management**: Flask sessions for user authentication
- **Forms**: Flask-WTF for form handling and validation
- **Security**: Werkzeug for password hashing and security utilities

### Frontend Architecture
- **Templating**: Jinja2 template engine
- **Styling**: Bootstrap 5 (dark theme) with Font Awesome icons
- **JavaScript**: Chart.js for dashboard analytics
- **Responsive Design**: Mobile-first Bootstrap grid system

### Application Structure
- **Entry Point**: `main.py` - Application runner
- **Core App**: `app.py` - Flask application initialization and database setup
- **Models**: `models.py` - Database models using SQLAlchemy
- **Routes**: `routes.py` - URL routing and view functions
- **Forms**: `forms.py` - WTF forms for user input validation
- **Utilities**: `utils.py` - Helper functions for parking operations

## Key Components

### Database Models
1. **User Model**: Handles both admin and regular user accounts with role-based access
2. **ParkingLot Model**: Manages parking lot information including location, pricing, and capacity
3. **ParkingSpot Model**: Tracks individual parking spots within lots (available/occupied status)
4. **Reservation Model**: Records parking sessions with timestamps and cost calculations

### Authentication System
- Session-based authentication using Flask sessions
- Role-based access control (admin vs user)
- Decorators for protecting routes (`login_required`, `admin_required`)
- Default admin account creation on first run

### Core Features
- **Admin Functions**: Create/manage parking lots, view system analytics, manage parking spots
- **User Functions**: Register/login, book parking spots, view booking history, release spots
- **Automatic Spot Allocation**: System automatically assigns available spots when booking
- **Cost Calculation**: Real-time calculation of parking fees based on duration and hourly rates

## Data Flow

### User Registration/Login Flow
1. User submits registration form
2. System validates unique username/email
3. Password is hashed and stored
4. User session is created upon successful login

### Parking Booking Flow
1. User selects available parking lot
2. System allocates first available spot
3. Reservation record is created with start timestamp
4. Spot status is updated to "occupied"

### Parking Release Flow
1. User initiates spot release
2. System calculates total cost based on duration
3. Spot status is updated to "available"
4. Reservation is completed with end timestamp and final cost

## External Dependencies

### Python Packages
- Flask: Web framework
- Flask-SQLAlchemy: Database ORM
- Flask-WTF: Form handling
- WTForms: Form validation
- Werkzeug: Security utilities

### Frontend Libraries
- Bootstrap 5: UI framework with dark theme
- Font Awesome: Icon library
- Chart.js: Data visualization for analytics

### Database
- SQLite: Embedded database (no external database server required)
- Automatic database creation through SQLAlchemy models

## Deployment Strategy

### Local Development
- Application runs on `0.0.0.0:5000` with debug mode enabled
- SQLite database file created automatically in project directory
- Environment variables for configuration (DATABASE_URL, SESSION_SECRET)

### Production Considerations
- Debug mode should be disabled
- Strong session secret key required
- Database URL can be configured via environment variables
- ProxyFix middleware included for reverse proxy deployments

### Key Configuration
- Database connection pooling configured for stability
- Automatic admin user creation on first run (username: admin, password: admin123)
- Session management with configurable secret key
- Logging configured for debugging

The application follows a traditional MVC pattern with clear separation of concerns, making it maintainable and extensible for future enhancements.