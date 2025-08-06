# CertifyHub - Digital Certificate Generator & Validator Portal

A complete web application for generating, managing, and validating digital certificates for events, courses, and achievements.

## Features

✅ **Admin Authentication** - Secure login/registration system
✅ **Event Management** - Create and manage events
✅ **CSV Upload** - Bulk participant upload with validation
✅ **Certificate Generation** - Professional PDF certificates with QR codes
✅ **Email Automation** - Automatic certificate delivery via email
✅ **Public Verification** - QR code and ID-based certificate validation
✅ **Admin Dashboard** - Comprehensive management interface

## Tech Stack

- **Backend**: Flask, SQLAlchemy, Flask-Login
- **Frontend**: Bootstrap 5, HTML5, CSS3
- **PDF Generation**: ReportLab
- **QR Codes**: qrcode library
- **Email**: SMTP integration
- **Database**: SQLite (development) / PostgreSQL (production)

## Installation

1. **Clone and navigate to the project**:
   ```bash
   cd certifyhub
   ```

2. **Create virtual environment**:
   ```bash
   python -m venv venv
   venv\Scripts\activate  # On Windows
   # source venv/bin/activate  # On Linux/Mac
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**:
   ```bash
   copy .env.example .env
   ```
   Edit `.env` file with your configuration:
   - Set a strong `SECRET_KEY`
   - Configure email settings for Gmail or your SMTP provider
   - Set `BASE_URL` for your deployment

5. **Initialize database**:
   ```bash
   python app.py
   ```
   The database will be created automatically on first run.

## Configuration

### Email Setup (Gmail)

1. Enable 2-Factor Authentication on your Gmail account
2. Generate an App Password:
   - Go to Google Account settings
   - Security → 2-Step Verification → App passwords
   - Generate password for "Mail"
3. Use your Gmail address as `MAIL_USERNAME`
4. Use the generated app password as `MAIL_PASSWORD`

### Environment Variables

```env
SECRET_KEY=your-secret-key-here
DATABASE_URL=sqlite:///certifyhub.db
MAIL_SERVER=smtp.gmail.com
MAIL_PORT=587
MAIL_USE_TLS=true
MAIL_USERNAME=your-email@gmail.com
MAIL_PASSWORD=your-app-password
BASE_URL=http://localhost:5000
```

## Usage

### 1. Admin Registration
- Visit `/register` to create an admin account
- Login at `/login`

### 2. Create Events
- Access the dashboard after login
- Click "Create New Event"
- Fill in event details (name, description, date)

### 3. Upload Participants
- Go to event details page
- Click "Upload CSV"
- Use the sample CSV format:
  ```csv
  name,email
  John Doe,john.doe@example.com
  Jane Smith,jane.smith@example.com
  ```

### 4. Generate Certificates
- Certificates are automatically generated after CSV upload
- Each certificate includes:
  - Professional PDF design
  - Unique certificate ID
  - QR code for verification
  - Participant and event details

### 5. Send Certificates
- Click "Send Certificates" to email all participants
- PDFs are automatically attached to emails
- Email status is tracked in the system

### 6. Verify Certificates
- Public verification at `/verify`
- Enter certificate ID or scan QR code
- Instant validation and certificate details

## API Endpoints

- `GET /` - Home page
- `GET /login` - Admin login
- `POST /register` - Admin registration
- `GET /dashboard` - Admin dashboard
- `GET /events/new` - Create event form
- `POST /events/<id>/upload-csv` - Upload participants
- `GET /events/<id>/send-emails` - Send certificates
- `GET /verify` - Certificate verification
- `GET /verify/<cert_id>` - Direct certificate view
- `GET /download-certificate/<cert_id>` - Download PDF
- `GET /sample-csv` - Download sample CSV

## File Structure

```
certifyhub/
├── app.py                 # Main Flask application
├── config.py             # Configuration settings
├── models.py             # Database models
├── forms.py              # WTForms forms
├── certificate_generator.py  # PDF and QR generation
├── email_service.py      # Email functionality
├── csv_utils.py          # CSV processing
├── requirements.txt      # Python dependencies
├── .env.example         # Environment template
├── templates/           # HTML templates
│   ├── base.html
│   ├── index.html
│   ├── dashboard.html
│   ├── verify.html
│   ├── certificate_detail.html
│   ├── auth/
│   │   ├── login.html
│   │   └── register.html
│   └── events/
│       ├── create.html
│       ├── detail.html
│       └── upload_csv.html
├── certificates/        # Generated certificates (auto-created)
├── uploads/             # Temporary CSV uploads (auto-created)
└── certifyhub.db        # SQLite database (auto-created)
```

## Security Features

- Password hashing with Werkzeug
- CSRF protection with Flask-WTF
- Session management with Flask-Login
- File upload validation
- Email validation
- SQL injection prevention with SQLAlchemy ORM

## Production Deployment

1. **Use PostgreSQL**:
   ```env
   DATABASE_URL=postgresql://username:password@localhost/certifyhub
   ```

2. **Set strong secret key**:
   ```python
   import secrets
   secrets.token_hex(16)
   ```

3. **Configure reverse proxy** (Nginx/Apache)
4. **Use HTTPS** for secure certificate delivery
5. **Set up backup** for database and certificates
6. **Configure proper logging**

## Troubleshooting

### Common Issues

1. **Email not sending**:
   - Check SMTP credentials
   - Verify Gmail app password
   - Check firewall/network settings

2. **Certificate generation fails**:
   - Ensure `certificates/` directory is writable
   - Check ReportLab installation

3. **CSV upload errors**:
   - Verify CSV format (name, email columns)
   - Check file permissions
   - Validate email addresses

### Support

For issues and feature requests, check the application logs and ensure all dependencies are properly installed.

## License

This project is open source and available under the MIT License.
