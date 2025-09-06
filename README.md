# Healthcare Management System - Backend API

A comprehensive Django REST Framework API for managing healthcare data including patients, doctors, and their relationships. Built with security, scalability, and maintainability in mind.

## Features

- **User Authentication**: JWT-based authentication system with registration and login
- **Patient Management**: Complete CRUD operations for patient records with medical history
- **Doctor Management**: Full doctor profile management with specializations and credentials
- **Patient-Doctor Mapping**: Flexible relationship management between patients and doctors
- **API Documentation**: Auto-generated Swagger/ReDoc documentation
- **Database**: PostgreSQL integration for production-ready data storage
- **Security**: Comprehensive input validation, JWT tokens, and CORS configuration

## Technology Stack

- **Backend Framework**: Django 4.2.7 with Django REST Framework 3.14.0
- **Database**: PostgreSQL with psycopg2
- **Authentication**: JWT tokens using djangorestframework-simplejwt
- **API Documentation**: Swagger/OpenAPI with drf-yasg
- **Security**: Django security middleware, CORS headers, input validation

## Quick Start

### Prerequisites

- Python 3.8 or higher
- PostgreSQL 12 or higher
- pip package manager

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd healthcare_backend
   ```

2. **Create virtual environment**
   ```bash
   python -m venv healthcare_env
   healthcare_env\Scripts\activate  # Windows
   # source healthcare_env/bin/activate  # macOS/Linux
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure database**
   - Create PostgreSQL database
   - Update database credentials in `healthcare_project/settings.py`
   - Or use `.env` file for environment variables

5. **Run database migrations**
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

6. **Create superuser (optional)**
   ```bash
   python manage.py createsuperuser
   ```

7. **Start development server**
   ```bash
   python manage.py runserver
   ```

The API will be available at `http://127.0.0.1:8000/`

## API Documentation

- **Swagger UI**: http://127.0.0.1:8000/swagger/
- **ReDoc**: http://127.0.0.1:8000/redoc/
- **Django Admin**: http://127.0.0.1:8000/admin/

## API Endpoints

### Authentication
- `POST /api/auth/register/` - Register new user
- `POST /api/auth/login/` - User login
- `GET /api/auth/profile/` - Get user profile
- `PUT /api/auth/profile/update/` - Update profile
- `POST /api/auth/profile/change-password/` - Change password

### Patients (Authentication Required)
- `POST /api/patients/` - Create patient
- `GET /api/patients/list/` - List patients
- `GET /api/patients/{id}/` - Get patient details
- `PUT /api/patients/{id}/update/` - Update patient
- `DELETE /api/patients/{id}/delete/` - Delete patient
- `POST /api/patients/{id}/restore/` - Restore patient

### Doctors (Authentication Required)
- `POST /api/doctors/` - Create doctor
- `GET /api/doctors/list/` - List doctors
- `GET /api/doctors/public/` - Public doctor list
- `GET /api/doctors/{id}/` - Get doctor details
- `PUT /api/doctors/{id}/update/` - Update doctor
- `DELETE /api/doctors/{id}/delete/` - Delete doctor

### Patient-Doctor Mappings (Authentication Required)
- `POST /api/mappings/` - Create relationship
- `GET /api/mappings/list/` - List mappings
- `GET /api/mappings/{id}/` - Get mapping details
- `PUT /api/mappings/{id}/update/` - Update mapping
- `DELETE /api/mappings/{id}/delete/` - Delete mapping
- `GET /api/mappings/patient/{patient_id}/doctors/` - Get patient's doctors
- `GET /api/mappings/doctor/{doctor_id}/patients/` - Get doctor's patients

## Configuration

### Environment Variables

Create a `.env` file based on `.env.example`:

```env
SECRET_KEY=your-secret-key-here
DEBUG=True
DB_NAME=healthcare_db
DB_USER=your_username
DB_PASSWORD=your_password
DB_HOST=localhost
DB_PORT=5432
```

### Database Configuration

Update `healthcare_project/settings.py` for your database:

```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'your_db_name',
        'USER': 'your_db_user',
        'PASSWORD': 'your_db_password',
        'HOST': 'localhost',
        'PORT': '5432',
    }
}
```

## Project Structure

```
healthcare_backend/
├── authentication/          # User authentication and profile management
├── patients/               # Patient management functionality
├── doctors/                # Doctor management functionality  
├── mappings/               # Patient-doctor relationship management
├── healthcare_project/     # Main Django project configuration
├── staticfiles/            # Static files for admin and API docs
├── requirements.txt        # Python dependencies
└── manage.py              # Django management script
```

## Security Features

- JWT token-based authentication
- Password validation and hashing
- CORS protection for cross-origin requests
- Input validation and sanitization
- SQL injection prevention through Django ORM
- XSS protection headers

## Testing

Run the test suite:

```bash
python manage.py test
```

Test specific applications:

```bash
python manage.py test authentication
python manage.py test patients
python manage.py test doctors
python manage.py test mappings
```

## Production Deployment

For production deployment:

1. Set `DEBUG = False`
2. Configure `ALLOWED_HOSTS`
3. Use environment variables for sensitive data
4. Set up proper database with connection pooling
5. Configure static file serving
6. Set up HTTPS
7. Configure logging and monitoring

## API Usage Example

### Register User
```bash
curl -X POST http://127.0.0.1:8000/api/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{
    "email": "doctor@hospital.com",
    "username": "drsmith",
    "first_name": "John",
    "last_name": "Smith",
    "password": "SecurePassword123!",
    "confirm_password": "SecurePassword123!"
  }'
```

### Login
```bash
curl -X POST http://127.0.0.1:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{
    "email": "doctor@hospital.com",
    "password": "SecurePassword123!"
  }'
```

### Create Patient (with JWT token)
```bash
curl -X POST http://127.0.0.1:8000/api/patients/ \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "first_name": "Jane",
    "last_name": "Doe",
    "date_of_birth": "1990-01-01",
    "gender": "F",
    "phone_number": "+1234567890",
    "email": "jane.doe@email.com"
  }'
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Ensure all tests pass
6. Submit a pull request

## License

This project is licensed under the MIT License.

## Support

For technical support, please refer to the API documentation at `/swagger/` or `/redoc/` endpoints.
