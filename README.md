pip# TSI Practice Application

A comprehensive Texas Success Initiative Assessment (TSIA2) practice application for students preparing for college readiness exams. Built with Python Flask, featuring Mathematics and English Language Arts Reading practice exams with detailed explanations and progress tracking.

## 🚀 Features

### Core Functionality
- **Secure Authentication**: OAuth2, SAML, and traditional login support
- **Practice Exams**: Adaptive question delivery with immediate feedback  
- **Personalized Learning**: AI-driven practice recommendations based on performance
- **Analytics Dashboard**: Comprehensive performance tracking and insights
- **Multi-tenant Architecture**: Support for multiple institutions with data isolation

### FERPA Compliance
- **Data Encryption**: End-to-end encryption of personally identifiable information
- **Consent Management**: Granular consent tracking and management
- **Audit Logging**: Comprehensive audit trail for all data access
- **Data Retention**: Automated data retention policy enforcement
- **Right to Be Forgotten**: Data deletion and anonymization capabilities

### Security Features
- **Encryption at Rest**: All sensitive data encrypted using Fernet (AES)
- **Secure Sessions**: JWT-based authentication with refresh tokens
- **Rate Limiting**: Protection against brute force and DDoS attacks
- **Input Validation**: Comprehensive input sanitization and validation
- **Security Headers**: HSTS, CSP, and other security headers implemented

## 🏗️ System Architecture

### High-Level Architecture Diagram

```
                    FERPA-Compliant Practice Exam Platform
                           System Architecture
    
┌─────────────────────────────────────────────────────────────────────────────────┐
│                                 CLIENT LAYER                                    │
├─────────────────────────────────────────────────────────────────────────────────┤
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐                │
│  │   Web Browser   │  │  Mobile Client  │  │   API Client    │                │
│  │   (Bootstrap)   │  │   (React Native)│  │   (REST/JSON)   │                │
│  └─────────────────┘  └─────────────────┘  └─────────────────┘                │
└─────────────────────────┬───────────────────────┬───────────────────────────────┘
                          │                       │
┌─────────────────────────┼───────────────────────┼───────────────────────────────┐
│                         │    PRESENTATION LAYER │                               │
├─────────────────────────┼───────────────────────┼───────────────────────────────┤
│  ┌─────────────────────┐│                       │┌─────────────────────────────┐│
│  │     Web Templates   ││  HTTPS/TLS 1.3        ││        API Gateway          ││
│  │   (Jinja2 + HTML)  ││  Rate Limiting         ││     (Flask Blueprints)      ││
│  └─────────────────────┘│  CSRF Protection       │└─────────────────────────────┘│
└─────────────────────────┼───────────────────────┼───────────────────────────────┘
                          │                       │
┌─────────────────────────┼───────────────────────┼───────────────────────────────┐
│                         │   APPLICATION LAYER   │                               │
├─────────────────────────┼───────────────────────┼───────────────────────────────┤
│                         ▼                       ▼                               │
│  ┌─────────────────────────────────────────────────────────────────────────────┐│
│  │                        Flask Application Factory                            ││
│  │                         (Multi-Tenant Core)                                ││
│  └─────────────────────────────────────────────────────────────────────────────┘│
│                                        │                                        │
│  ┌─────────────────┐ ┌─────────────────┐ ┌─────────────────┐ ┌─────────────────┐│
│  │   Auth Module   │ │   Main Module   │ │   API Module    │ │  Admin Module   ││
│  │                 │ │                 │ │                 │ │                 ││
│  │ • OAuth2/SAML   │ │ • Exam Engine   │ │ • Practice API  │ │ • User Mgmt     ││
│  │ • JWT Tokens    │ │ • Results       │ │ • Analytics API │ │ • Audit Logs    ││
│  │ • Session Mgmt  │ │ • Templates     │ │ • Admin API     │ │ • FERPA Reports ││
│  │ • Rate Limiting │ │ • Dashboard     │ │ • Data Export   │ │ • Compliance    ││
│  └─────────────────┘ └─────────────────┘ └─────────────────┘ └─────────────────┘│
│                                        │                                        │
│  ┌─────────────────────────────────────────────────────────────────────────────┐│
│  │                            Service Layer                                    ││
│  │                                                                             ││
│  │  ┌──────────────┐ ┌──────────────┐ ┌──────────────┐ ┌──────────────────┐  ││
│  │  │   Practice   │ │   Security   │ │  Analytics   │ │   AI Algorithms  │  ││
│  │  │   Engine     │ │   Service    │ │   Service    │ │   & Personalization │  ││
│  │  │              │ │              │ │              │ │                  │  ││
│  │  │ • Adaptive   │ │ • Encryption │ │ • Performance│ │ • Recommendations│  ││
│  │  │   Questions  │ │ • FERPA      │ │   Tracking   │ │ • Learning Paths │  ││
│  │  │ • Scoring    │ │ • Audit Log  │ │ • Reports    │ │ • Difficulty     │  ││
│  │  │ • Progress   │ │ • Consent    │ │ • Dashboards │ │   Adjustment     │  ││
│  │  └──────────────┘ └──────────────┘ └──────────────┘ └──────────────────┘  ││
│  └─────────────────────────────────────────────────────────────────────────────┘│
└─────────────────────────┬───────────────────────┬───────────────────────────────┘
                          │                       │
┌─────────────────────────┼───────────────────────┼───────────────────────────────┐
│                         │      DATA LAYER       │                               │
├─────────────────────────┼───────────────────────┼───────────────────────────────┤
│                         ▼                       ▼                               │
│  ┌─────────────────────────────────────────────────────────────────────────────┐│
│  │                        SQLAlchemy ORM                                       ││
│  │                  (Multi-Tenant Data Isolation)                             ││
│  └─────────────────────────────────────────────────────────────────────────────┘│
│                                     │                                           │
│  ┌─────────────────┐ ┌─────────────────┐ ┌─────────────────┐ ┌─────────────────┐│
│  │   Tenant Data   │ │   User Data     │ │   Exam Data     │ │   Analytics     ││
│  │                 │ │                 │ │                 │ │      Data       ││
│  │ • Organizations │ │ • Profiles      │ │ • Questions     │ │ • Results       ││
│  │ • Configurations│ │ • Roles         │ │ • Answer Choices│ │ • Progress      ││
│  │ • Settings      │ │ • Permissions   │ │ • Exams         │ │ • Performance   ││
│  │ • Encryption    │ │ • Sessions      │ │ • Categories    │ │ • Audit Trails  ││
│  └─────────────────┘ └─────────────────┘ └─────────────────┘ └─────────────────┘│
└─────────────────────────┬───────────────────────┬───────────────────────────────┘
                          │                       │
┌─────────────────────────┼───────────────────────┼───────────────────────────────┐
│                         │    STORAGE LAYER      │                               │
├─────────────────────────┼───────────────────────┼───────────────────────────────┤
│                         ▼                       ▼                               │
│  ┌─────────────────────────────────┐  ┌─────────────────────────────────┐       │
│  │          SQLite Database        │  │         Redis Cache             │       │
│  │        (Development Mode)       │  │       (Session Storage)         │       │
│  │                                 │  │                                 │       │
│  │ • ACID Transactions             │  │ • Session Management            │       │
│  │ • Foreign Key Constraints       │  │ • Temporary Data Cache          │       │
│  │ • Data Integrity                │  │ • Rate Limiting Counters        │       │
│  │ • Backup Support                │  │ • Performance Optimization      │       │
│  └─────────────────────────────────┘  └─────────────────────────────────┘       │
│                         │                       │                               │
│  ┌─────────────────────────────────┐  ┌─────────────────────────────────┐       │
│  │        File Storage             │  │      Configuration Files        │       │
│  │       (Encrypted PII)           │  │                                 │       │
│  │                                 │  │ • Environment Variables         │       │
│  │ • Encrypted User Data           │  │ • Application Settings          │       │
│  │ • FERPA-Compliant Storage       │  │ • Security Configurations       │       │
│  │ • Backup & Recovery             │  │ • Deployment Configurations     │       │
│  └─────────────────────────────────┘  └─────────────────────────────────┘       │
└─────────────────────────────────────────────────────────────────────────────────┘

                                  SECURITY LAYERS
                         (Applied Across All Components)

┌─────────────────────────────────────────────────────────────────────────────────┐
│  ┌─────────────────┐ ┌─────────────────┐ ┌─────────────────┐ ┌─────────────────┐│
│  │  Authentication │ │   Authorization │ │   Encryption    │ │   Compliance    ││
│  │                 │ │                 │ │                 │ │                 ││
│  │ • OAuth2/SAML   │ │ • Role-Based    │ │ • AES-256       │ │ • FERPA         ││
│  │ • JWT Tokens    │ │   Access Control│ │ • TLS 1.3       │ │ • Audit Logging ││
│  │ • MFA Support   │ │ • Tenant        │ │ • Data at Rest  │ │ • Data Retention││
│  │ • Session Mgmt  │ │   Isolation     │ │ • Key Management│ │ • Right to Delete││
│  └─────────────────┘ └─────────────────┘ └─────────────────┘ └─────────────────┘│
└─────────────────────────────────────────────────────────────────────────────────┘
```

### Component Interaction Flow

```
1. User Authentication Flow:
   Browser → Auth Module → JWT Token → Session Storage → User Dashboard

2. Exam Taking Flow:
   Student → Exam Engine → Practice Service → Question DB → Results Storage

3. Analytics Flow:
   Performance Data → Analytics Service → AI Algorithms → Recommendations

4. FERPA Compliance Flow:
   User Action → Audit Service → Encrypted Logs → Compliance Reports

5. Multi-Tenant Data Flow:
   Request → Tenant Validation → Data Isolation → Encrypted Storage
```

### Tech Stack
- **Backend**: Python 3.11, Flask, SQLAlchemy, Celery
- **Frontend**: React 18, TypeScript, Material-UI
- **Database**: PostgreSQL 15, Redis 7
- **Infrastructure**: Docker, Nginx, Prometheus, Grafana
- **Security**: Cryptography, bcrypt, JWT

## 📋 Prerequisites

- Docker 20.10+
- Docker Compose 2.0+
- Git
- OpenSSL (for SSL certificates)

## 🚀 Quick Start

1. **Clone the repository**
   ```bash
   git clone https://github.com/your-org/ferpa-exam-platform.git
   cd ferpa-exam-platform
   ```

2. **Configure environment**
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

3. **Deploy application**
   ```bash
   chmod +x deploy.sh
   ./deploy.sh dev
   ```

4. **Access the application**
   - Web Application: https://localhost
   - Grafana Dashboard: http://localhost:3000 (admin/admin)
   - Prometheus: http://localhost:9090

## 🔧 Configuration

### Environment Variables

Create a `.env` file based on `.env.example`:

```bash
# Database Configuration
DATABASE_URL=postgresql://username:password@localhost:5432/exam_platform
REDIS_URL=redis://localhost:6379/0

# Flask Configuration
SECRET_KEY=your-secret-key-here
FLASK_ENV=development
FLASK_DEBUG=True

# Authentication
JWT_SECRET_KEY=your-jwt-secret-key
OAUTH_CLIENT_ID=your-oauth-client-id
OAUTH_CLIENT_SECRET=your-oauth-client-secret

# Encryption
MASTER_KEY=your-master-encryption-key
SALT=your-encryption-salt

# AWS Configuration (optional)
AWS_ACCESS_KEY_ID=your-aws-access-key
AWS_SECRET_ACCESS_KEY=your-aws-secret-key
S3_BUCKET=your-s3-bucket-name
```

### Required Configuration
- `SECRET_KEY`: Flask secret key for session management
- `JWT_SECRET_KEY`: JWT token signing key  
- `MASTER_KEY`: Master encryption key for PII data
- `POSTGRES_PASSWORD`: Database password
- `REDIS_PASSWORD`: Redis password

## 🚀 Deployment

### Development Deployment
```bash
./deploy.sh dev
```

### Production Deployment
```bash
./deploy.sh prod
```

### Available Commands
```bash
./deploy.sh build      # Build application images
./deploy.sh stop       # Stop all services
./deploy.sh restart    # Restart services
./deploy.sh cleanup    # Remove containers and volumes
./deploy.sh backup     # Create database backup
./deploy.sh logs       # View application logs
./deploy.sh status     # Show system status
./deploy.sh test       # Run test suite
```

## 📊 Monitoring & Analytics

### Built-in Dashboards
- **Student Dashboard**: Personal progress, recommendations, recent activity
- **Instructor Dashboard**: Class performance, question analytics, student progress
- **Admin Dashboard**: System metrics, FERPA compliance, security monitoring

### Monitoring Stack
- **Prometheus**: Metrics collection and alerting
- **Grafana**: Visualization and dashboards  
- **Fluentd**: Log aggregation and processing
- **Custom Metrics**: Application-specific performance indicators

## 🔒 FERPA Compliance Features

### Data Protection
- **Encryption**: All PII encrypted with tenant-specific keys
- **Access Control**: Role-based access with strict tenant isolation
- **Consent Management**: Granular consent tracking and enforcement
- **Data Retention**: Automated retention policy compliance

### Audit & Compliance
- **Comprehensive Logging**: All data access and modifications logged
- **Compliance Reports**: Automated FERPA compliance reporting  
- **Data Export**: Complete user data export for portability
- **Right to Deletion**: Secure data deletion and anonymization

### Security Monitoring
- **Threat Detection**: Automated detection of unusual access patterns
- **Brute Force Protection**: Rate limiting and account lockout
- **Security Alerts**: Real-time security event notifications
- **Vulnerability Scanning**: Regular security assessments

## 🧪 Testing

### Running Tests
```bash
# Run all tests
./deploy.sh test

# Run specific test suite  
docker-compose exec web python -m pytest tests/unit/
docker-compose exec web python -m pytest tests/integration/
docker-compose exec web python -m pytest tests/security/
```

### Test Coverage
- Unit tests for all business logic
- Integration tests for API endpoints
- Security tests for authentication and authorization
- FERPA compliance tests for data handling

## 📚 API Documentation

### Authentication Endpoints
```
POST /auth/login              # User login
POST /auth/logout             # User logout  
POST /auth/refresh            # Refresh JWT token
POST /auth/consent            # Record user consent
GET  /auth/oauth/login/<provider>  # OAuth login
```

### Practice & Exam Endpoints
```
GET  /api/practice/recommendations  # Get practice recommendations
GET  /api/practice/adaptive        # Get adaptive practice set
POST /api/practice/submit          # Submit practice answers
GET  /api/practice/progress        # Get practice progress
```

### Analytics Endpoints
```
GET  /api/analytics/dashboard      # Get dashboard data
GET  /api/analytics/question/<id>  # Get question analytics
GET  /api/analytics/export         # Export analytics data
```

### Admin Endpoints
```
GET  /admin/users                  # Manage users
GET  /admin/ferpa/audit-logs       # FERPA audit logs
GET  /admin/ferpa/data-retention   # Data retention management
POST /admin/ferpa/data-export/<id> # Export user data
```

## 🛡️ Security Best Practices

### Application Security
- Input validation and sanitization
- SQL injection prevention  
- XSS protection
- CSRF protection
- Secure headers implementation

### Infrastructure Security
- Container security scanning
- Network segmentation
- SSL/TLS encryption
- Regular security updates
- Backup encryption

### Compliance Security
- Data encryption at rest and in transit
- Access logging and monitoring
- Regular compliance audits
- Incident response procedures

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

### Development Guidelines
- Follow PEP 8 for Python code
- Use TypeScript for React components
- Write comprehensive tests
- Update documentation
- Ensure FERPA compliance

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🔍 Diagnostic & Troubleshooting Guide

### System Architecture for Debugging

Use this architecture diagram to identify the component causing issues:

**Request Flow Path:**
```
1. Client Request → Flask App Factory → Blueprint Router → Route Handler
2. Route Handler → Service Layer → Data Layer → Database/Cache
3. Response → Template Rendering → Client Display
```

**Common Issue Locations:**

**Authentication Issues:**
- Check: `app/auth/routes.py` (login logic)
- Check: `app/__init__.py` (user_loader function)
- Database: User table, password hashing
- Session: Flask-Login session management

**Database Issues:**
- Models: `app/models.py` (table definitions)
- Migrations: Database schema changes
- Connections: SQLAlchemy connection strings
- Data: Sample data scripts (`create_sample_data.py`)

**Template Issues:**
- Templates: `app/templates/` directory
- Static Files: CSS, JS, images
- Jinja2: Template inheritance and variables
- Bootstrap: UI framework integration

**Application Startup Issues:**
- Entry Point: `app.py` (main application file)
- Configuration: `config.py`, `.env` file
- Dependencies: `requirements.txt`
- Database Init: Table creation and sample data

### Key Files for Diagnostics

```
📁 TSItutor1/
├── 📄 app.py                    # Main application entry point
├── 📄 config.py                 # Configuration management
├── 📄 .env                      # Environment variables
├── 📁 app/
│   ├── 📄 __init__.py          # Application factory & user_loader
│   ├── 📄 models.py            # Database models (User, Exam, Question)
│   ├── 📁 auth/
│   │   └── 📄 routes.py        # Authentication logic
│   ├── 📁 main/
│   │   └── 📄 routes.py        # Main app routes & exam logic
│   └── 📁 templates/
│       ├── 📄 base.html        # Base template
│       ├── 📄 login.html       # Login page
│       ├── 📄 dashboard.html   # User dashboard
│       └── 📄 take_exam.html   # Exam interface
└── 📄 create_sample_data.py    # Sample data generation
```

### Common Error Patterns

**1. Template Not Found (Jinja2 Error):**
- Location: Template rendering in routes
- Fix: Check template path in `app/templates/`
- Debug: Verify Flask app template folder configuration

**2. User Loader Missing (Flask-Login Error):**
- Location: `app/__init__.py` line 47-49
- Fix: Ensure `@login_manager.user_loader` function exists
- Debug: Check user_loader returns valid User object

**3. Database Model Errors:**
- Location: `app/models.py`
- Fix: Check field types, foreign keys, relationships
- Debug: Use SQLAlchemy logging to see generated SQL

**4. Authentication Failures:**
- Location: `app/auth/routes.py`
- Fix: Check password hashing, user lookup, session creation
- Debug: Add logging to login flow

**5. Question/Exam Display Issues:**
- Location: `app/main/routes.py` exam routes
- Fix: Check database relationships, query filters
- Debug: Verify sample data exists and relationships work

### Quick Diagnostic Commands

```bash
# Check if database tables exist
python -c "from app import create_app, db; app=create_app(); 
with app.app_context(): print([table.name for table in db.metadata.tables.values()])"

# Verify sample data
python -c "from app import create_app, db; from app.models import User, Exam; 
app=create_app(); with app.app_context(): 
print(f'Users: {User.query.count()}, Exams: {Exam.query.count()}')"

# Test authentication
python -c "from app import create_app, db; from app.models import User; 
app=create_app(); with app.app_context(): 
user=User.query.first(); print(f'User: {user.email if user else None}')"

# Check template location
python -c "from app import create_app; app=create_app(); 
print(f'Template folder: {app.template_folder}')"
```

### Performance Monitoring

**Key Metrics to Monitor:**
- Database query count and timing
- Template rendering time
- Authentication request latency
- Exam submission processing time
- Memory usage during exam sessions

**Logging Locations:**
- Application logs: Flask debug output
- Database logs: SQLAlchemy query logging
- Authentication logs: Login attempts, failures
- FERPA audit logs: Data access tracking

## 🆘 Support

### Documentation
- [API Documentation](docs/api.md)
- [Deployment Guide](docs/deployment.md)
- [FERPA Compliance](docs/ferpa.md)
- [Security Guide](docs/security.md)

### Getting Help
- Create an issue for bug reports
- Use discussions for questions
- Check the FAQ section
- Contact support for enterprise customers

## 🏢 Enterprise Features

- **Single Sign-On**: Enterprise SSO integration
- **Advanced Analytics**: Custom reporting and dashboards
- **Scalability**: Multi-region deployment support
- **Professional Support**: 24/7 technical support
- **Custom Development**: Tailored features and integrations

## 📈 Roadmap

- [ ] Mobile application
- [ ] Advanced AI tutoring
- [ ] Blockchain certificates
- [ ] Multi-language support
- [ ] Advanced proctoring
- [ ] LTI integration

---

**Built with ❤️ for TSI test preparation by the TSI Practice Application Team**