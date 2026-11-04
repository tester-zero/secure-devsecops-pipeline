# SecureCloud REST API

SecureCloud is a lightweight, modular Python Flask REST API designed as part of a secure DevSecOps CI/CD portfolio project. It is architected for containerized deployment (Docker) and serverless execution on AWS Lambda.

---

## 1. Application Purpose

The primary purpose of SecureCloud is to serve as a secure, production-grade baseline web service that demonstrates DevSecOps best practices:
- **Lightweight REST API** returning standardized JSON payloads.
- **Centralized Error Handling** preventing leakage of internal stack traces and implementation details.
- **Environment-Driven Configuration** with validation and secure defaults.
- **Production-Ready Logging** without sensitive credential leakage.
- **Decoupled Architecture** compatible with local development, unit testing, Docker, and AWS Lambda container deployment.

---

## 2. Required Dependencies

Dependencies are explicitly pinned for reproducible builds:

### Runtime Dependencies (`app/requirements.txt`)
- `Flask==3.0.3`: Core WSGI web application framework.
- `Werkzeug==3.0.3`: Comprehensive WSGI web server and routing library.

### Development & Testing Dependencies (`requirements-dev.txt`)
- `pytest==8.3.3`: Automated test framework.

---

## 3. Installation

### Prerequisites
- Python 3.10+ (tested with Python 3.14)
- `pip` and `virtualenv`

### Step 1: Create and Activate Virtual Environment

```bash
# Create a virtual environment
python3 -m venv .venv

# Activate the virtual environment
# On Linux/macOS:
source .venv/bin/activate

# On Windows (PowerShell):
# .venv\Scripts\Activate.ps1
```

### Step 2: Install Dependencies

```bash
# Install runtime dependencies
pip install -r app/requirements.txt

# Or install all dependencies including test framework (pytest)
pip install -r requirements-dev.txt
```

---

## 4. Local Execution

### Starting the Flask Application

Run the application directly using Python:

```bash
python app/app.py
```

By default, the application listens on `0.0.0.0:5000`.

### Configuration via Environment Variables

The application can be customized using environment variables:

| Variable | Description | Default |
|---|---|---|
| `APP_NAME` | Name of the application | `SecureCloud` |
| `APP_VERSION` | Application version tag | `1.0.0` |
| `APP_ENV` | Deployment environment (`development`, `staging`, `production`, `testing`) | `development` |
| `FLASK_DEBUG` | Enable debug mode (`true`/`false`) — disabled automatically in `production` | `false` |
| `LOG_LEVEL` | Logging level (`DEBUG`, `INFO`, `WARNING`, `ERROR`) | `INFO` |
| `HOST` | Bind address | `0.0.0.0` |
| `PORT` | Listening port | `5000` |

Example running in production mode:
```bash
APP_ENV=production APP_VERSION=1.2.0 python app/app.py
```

---

## 5. Available API Endpoints

### 1. `GET /` — Root Information
Returns application summary, description, version, and running status.

**cURL Command:**
```bash
curl -X GET http://127.0.0.1:5000/
```

**Expected Response (`200 OK`):**
```json
{
  "application": "SecureCloud",
  "description": "SecureCloud lightweight REST API service",
  "status": "running",
  "version": "1.0.0"
}
```

---

### 2. `GET /health` — Health Check
Health probe endpoint used by Docker, load balancers, and AWS Lambda/ECS/Kubernetes probes.

**cURL Command:**
```bash
curl -X GET http://127.0.0.1:5000/health
```

**Expected Response (`200 OK`):**
```json
{
  "application": "SecureCloud",
  "status": "healthy"
}
```

---

### 3. `GET /version` — Version Information
Returns version and active deployment environment details.

**cURL Command:**
```bash
curl -X GET http://127.0.0.1:5000/version
```

**Expected Response (`200 OK`):**
```json
{
  "application": "SecureCloud",
  "environment": "development",
  "version": "1.0.0"
}
```

---

### Error Responses
All error conditions return uniform JSON responses. Internal stack traces are never exposed.

**cURL Command (Testing 404):**
```bash
curl -i -X GET http://127.0.0.1:5000/unknown-path
```

**Expected Response (`404 Not Found`):**
```json
{
  "error": "Not Found",
  "message": "The requested resource was not found on this server."
}
```

---

## 6. Automated Testing

Automated tests are implemented using `pytest` and Flask's isolated test client. Tests run locally without requiring any external server, database, or AWS connectivity.

### Running Tests

```bash
# Run the test suite
pytest

# Run tests with verbose output
pytest -v

# Run with test coverage report (if pytest-cov is installed)
pytest -v tests/
```

### Test Coverage Highlights
- `test_root_endpoint_status_code` & `test_root_endpoint_payload_structure`: Verifies HTTP 200 and schema for root endpoint.
- `test_health_endpoint_status_code` & `test_health_endpoint_payload`: Verifies health check returns HTTP 200 and `{"status": "healthy", "application": "SecureCloud"}`.
- `test_version_endpoint_status_code` & `test_version_endpoint_payload`: Verifies version metadata.
- `test_version_configurable_via_environment`: Validates runtime configuration overrides.
- `test_unknown_endpoint_returns_404` & `test_404_error_response_structure`: Tests 404 handler and error payload structure.
- `test_500_error_response_structure`: Ensures unexpected exceptions return HTTP 500 without leaking stack traces.
- `test_validate_environment`: Tests environment validation logic.
