# Architecture Documentation

## Retail Management System Architecture

### Overview
Full-stack retail management system built with Flask (Python) backend and HTML/CSS/JavaScript frontend.

### System Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    Frontend Layer                       │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐             │
│  │  Pages   │  │Components│  │  Styles  │             │
│  └──────────┘  └──────────┘  └──────────┘             │
│  ┌──────────┐  ┌──────────┐                            │
│  │ Services │  │  Utils   │                            │
│  └──────────┘  └──────────┘                            │
└─────────────────────────────────────────────────────────┘
                        ↕ HTTP/REST API
┌─────────────────────────────────────────────────────────┐
│                    Backend Layer                         │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐             │
│  │ Routes   │→ │Controllers│→ │ Services │             │
│  └──────────┘  └──────────┘  └──────────┘             │
│  ┌──────────┐  ┌──────────┐                            │
│  │  Models  │  │   Utils  │                            │
│  └──────────┘  └──────────┘                            │
└─────────────────────────────────────────────────────────┘
                        ↕
┌─────────────────────────────────────────────────────────┐
│                  Data Layer                              │
│  ┌──────────┐  ┌──────────┐                            │
│  │ SQLite   │  │   CSV    │                            │
│  │ Database │  │ Dataset  │                            │
│  └──────────┘  └──────────┘                            │
└─────────────────────────────────────────────────────────┘
```

### Backend Architecture

#### Controllers
Handle HTTP requests and responses:
- `auth_controller.py` - Authentication logic
- `dashboard_controller.py` - Dashboard logic
- `sales_controller.py` - Sales API logic

#### Services
Business logic layer:
- `dataset_service.py` - Dataset loading and management
- `filter_service.py` - Data filtering, sorting, pagination

#### Models
Data models and database:
- `database.py` - Database initialization and connection

#### Routes
Route definitions:
- `auth_routes.py` - Authentication routes
- `dashboard_routes.py` - Dashboard routes
- `api_routes.py` - API endpoints

#### Utils
Utility functions:
- `auth_utils.py` - Authentication helpers

### Frontend Architecture

#### Pages
HTML pages with embedded CSS and JavaScript:
- `login.html` - Login page
- `signup.html` - Signup page
- `dashboard.html` - Main dashboard
- `logout.html` - Logout page

#### Services
API communication (if separated):
- API service functions

#### Utils
JavaScript utilities:
- Helper functions for common operations

#### Styles
CSS files:
- `style.css` - Additional styles

### Data Flow

1. **User Request** → Frontend (HTML/JS)
2. **API Call** → Backend Routes
3. **Route Handler** → Controller
4. **Controller** → Service Layer
5. **Service** → Database/CSV Dataset
6. **Response** → Controller → Route → Frontend

### Security

- Session-based authentication
- Protected routes with login requirement
- SQL injection prevention (parameterized queries)
- CORS enabled for API endpoints

### Performance

- Dataset loaded in memory for fast queries
- Database indexes for optimized searches
- Pagination for large datasets
- Efficient filtering and sorting

### Scalability Considerations

- Can migrate to PostgreSQL/MySQL for production
- Can implement Redis caching
- Can add API rate limiting
- Can implement microservices architecture

