from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, send_file, session
from flask_login import LoginManager, login_user, logout_user, login_required, current_user, fresh_login_required
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
import os
from datetime import datetime, timedelta
import pandas as pd

from config import Config
from models import db, Admin, Event, Participant, Certificate
from forms import LoginForm, RegisterForm, EventForm, CSVUploadForm, VerifyForm
from certificate_generator import CertificateGenerator
from email_service import EmailService
from csv_utils import CSVProcessor

app = Flask(__name__)
app.config.from_object(Config)

# Session configuration for better security
app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(hours=2)
app.config['SESSION_COOKIE_SECURE'] = False  # Set to True in production with HTTPS
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'

# Initialize extensions
db.init_app(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'
login_manager.login_message = 'Please log in to access this page.'
login_manager.session_protection = 'strong'

# Create upload directories
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs(app.config['CERTIFICATES_FOLDER'], exist_ok=True)

# Initialize services
cert_generator = CertificateGenerator(app.config['CERTIFICATES_FOLDER'])
csv_processor = CSVProcessor()

@login_manager.user_loader
def load_user(user_id):
    return Admin.query.get(int(user_id))

@app.before_request
def before_request():
    # Make session permanent
    session.permanent = True
    
    # Check if user is trying to access admin pages after logout
    if request.endpoint and request.endpoint.startswith('admin') and not current_user.is_authenticated:
        return redirect(url_for('login'))
    
    # Add cache control headers for authenticated pages
    if current_user.is_authenticated:
        session['last_activity'] = datetime.utcnow().isoformat()

@app.after_request
def after_request(response):
    # Add security headers
    if current_user.is_authenticated or request.endpoint in ['dashboard', 'create_event', 'event_detail', 'upload_csv']:
        response.headers['Cache-Control'] = 'no-cache, no-store, must-revalidate, private'
        response.headers['Pragma'] = 'no-cache'
        response.headers['Expires'] = '0'
    return response

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    
    form = LoginForm()
    if form.validate_on_submit():
        admin = Admin.query.filter_by(username=form.username.data).first()
        if admin and check_password_hash(admin.password_hash, form.password.data):
            login_user(admin)
            flash('Logged in successfully!', 'success')
            return redirect(url_for('dashboard'))
        flash('Invalid username or password', 'error')
    
    return render_template('auth/login.html', form=form)

@app.route('/register', methods=['GET', 'POST'])
def register():
    form = RegisterForm()
    if form.validate_on_submit():
        # Check if username already exists
        if Admin.query.filter_by(username=form.username.data).first():
            flash('Username already exists', 'error')
            return render_template('auth/register.html', form=form)
        
        # Check if email already exists
        if Admin.query.filter_by(email=form.email.data).first():
            flash('Email already registered', 'error')
            return render_template('auth/register.html', form=form)
        
        # Create new admin
        admin = Admin(
            username=form.username.data,
            email=form.email.data,
            password_hash=generate_password_hash(form.password.data)
        )
        db.session.add(admin)
        db.session.commit()
        
        flash('Registration successful! Please log in.', 'success')
        return redirect(url_for('login'))
    
    return render_template('auth/register.html', form=form)

@app.route('/logout')
@login_required
def logout():
    # Clear all session data first
    session.clear()
    # Then logout the user
    logout_user()
    flash('You have been logged out successfully.', 'info')
    
    # Create response with strong cache prevention
    response = redirect(url_for('index'))
    response.headers['Cache-Control'] = 'no-cache, no-store, must-revalidate, private'
    response.headers['Pragma'] = 'no-cache'
    response.headers['Expires'] = '0'
    response.headers['Last-Modified'] = datetime.utcnow().strftime('%a, %d %b %Y %H:%M:%S GMT')
    
    # Set cookie expiration to past date to force deletion
    response.set_cookie('session', '', expires=0)
    response.set_cookie('remember_token', '', expires=0)
    
    return response

@app.route('/dashboard')
@login_required
def dashboard():
    events = Event.query.filter_by(admin_id=current_user.id).order_by(Event.created_at.desc()).all()
    total_events = len(events)
    total_certificates = Certificate.query.join(Event).filter(Event.admin_id == current_user.id).count()
    
    return render_template('dashboard.html', 
                         events=events, 
                         total_events=total_events,
                         total_certificates=total_certificates)

@app.route('/events/new', methods=['GET', 'POST'])
@login_required
def create_event():
    form = EventForm()
    if form.validate_on_submit():
        event = Event(
            name=form.name.data,
            description=form.description.data,
            event_date=form.event_date.data,
            admin_id=current_user.id
        )
        db.session.add(event)
        db.session.commit()
        
        flash('Event created successfully!', 'success')
        return redirect(url_for('event_detail', event_id=event.id))
    
    return render_template('events/create.html', form=form)

@app.route('/events/<int:event_id>')
@login_required
def event_detail(event_id):
    event = Event.query.filter_by(id=event_id, admin_id=current_user.id).first_or_404()
    certificates = Certificate.query.filter_by(event_id=event_id).all()
    
    return render_template('events/detail.html', event=event, certificates=certificates)

@app.route('/events/<int:event_id>/upload-csv', methods=['GET', 'POST'])
@login_required
def upload_csv(event_id):
    event = Event.query.filter_by(id=event_id, admin_id=current_user.id).first_or_404()
    form = CSVUploadForm()
    
    if form.validate_on_submit():
        file = form.csv_file.data
        filename = secure_filename(file.filename)
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(file_path)
        
        # Process CSV
        participants_data, message = csv_processor.process_csv(file_path)
        
        if participants_data is None:
            flash(f'CSV processing failed: {message}', 'error')
            os.remove(file_path)  # Clean up uploaded file
            return render_template('events/upload_csv.html', form=form, event=event)
        
        # Store participants and generate certificates
        certificates_generated = 0
        for participant_data in participants_data:
            # Check if participant already exists
            participant = Participant.query.filter_by(email=participant_data['email']).first()
            if not participant:
                participant = Participant(
                    name=participant_data['name'],
                    email=participant_data['email']
                )
                db.session.add(participant)
                db.session.flush()  # Get the ID
            
            # Check if certificate already exists for this participant and event
            existing_cert = Certificate.query.filter_by(
                participant_id=participant.id,
                event_id=event.id
            ).first()
            
            if not existing_cert:
                # Create certificate record
                certificate = Certificate(
                    participant_id=participant.id,
                    event_id=event.id
                )
                db.session.add(certificate)
                db.session.flush()  # Get the certificate ID
                
                # Generate certificate files
                cert_files = cert_generator.generate_certificate(
                    participant.name,
                    event.name,
                    event.event_date,
                    certificate.certificate_id,
                    certificate.verification_url
                )
                
                # Update certificate with file paths
                certificate.pdf_path = cert_files['pdf_path']
                certificate.qr_code_path = cert_files['qr_path']
                certificates_generated += 1
        
        db.session.commit()
        os.remove(file_path)  # Clean up uploaded file
        
        flash(f'Successfully processed CSV and generated {certificates_generated} certificates!', 'success')
        return redirect(url_for('event_detail', event_id=event.id))
    
    return render_template('events/upload_csv.html', form=form, event=event)

@app.route('/events/<int:event_id>/send-emails')
@login_required
def send_certificates_email(event_id):
    event = Event.query.filter_by(id=event_id, admin_id=current_user.id).first_or_404()
    
    # Check if email is configured
    if not app.config['MAIL_USERNAME'] or not app.config['MAIL_PASSWORD']:
        flash('Email configuration is missing. Please configure MAIL_USERNAME and MAIL_PASSWORD in your environment variables.', 'error')
        return redirect(url_for('event_detail', event_id=event.id))
    
    # Get certificates that haven't been emailed yet
    certificates = Certificate.query.filter_by(event_id=event_id, email_sent=False).all()
    
    if not certificates:
        flash('No certificates to send or all certificates have already been sent.', 'info')
        return redirect(url_for('event_detail', event_id=event.id))
    
    # Initialize email service
    email_service = EmailService(
        app.config['MAIL_SERVER'],
        app.config['MAIL_PORT'],
        app.config['MAIL_USERNAME'],
        app.config['MAIL_PASSWORD'],
        app.config['MAIL_USE_TLS']
    )
    
    # Prepare certificate data for bulk sending
    certificates_data = []
    for cert in certificates:
        certificates_data.append({
            'email': cert.participant.email,
            'name': cert.participant.name,
            'event_name': event.name,
            'certificate_path': cert.pdf_path,
            'certificate_id': cert.certificate_id
        })
    
    # Send emails
    results = email_service.send_bulk_certificates(certificates_data)
    
    # Update database with email status
    sent_count = 0
    for i, result in enumerate(results):
        cert = certificates[i]
        if result['success']:
            cert.email_sent = True
            cert.email_sent_at = datetime.utcnow()
            sent_count += 1
    
    db.session.commit()
    
    flash(f'Successfully sent {sent_count} out of {len(certificates)} certificates via email!', 'success')
    return redirect(url_for('event_detail', event_id=event.id))

@app.route('/verify', methods=['GET', 'POST'])
def verify_certificate():
    form = VerifyForm()
    certificate = None
    
    if form.validate_on_submit():
        certificate = Certificate.query.filter_by(certificate_id=form.certificate_id.data).first()
        if not certificate:
            flash('Certificate not found. Please check the Certificate ID.', 'error')
    
    return render_template('verify.html', form=form, certificate=certificate)

@app.route('/verify/<certificate_id>')
def verify_certificate_direct(certificate_id):
    certificate = Certificate.query.filter_by(certificate_id=certificate_id).first_or_404()
    return render_template('certificate_detail.html', certificate=certificate)

@app.route('/download-certificate/<certificate_id>')
def download_certificate(certificate_id):
    certificate = Certificate.query.filter_by(certificate_id=certificate_id).first_or_404()
    
    if not os.path.exists(certificate.pdf_path):
        flash('Certificate file not found.', 'error')
        return redirect(url_for('verify_certificate'))
    
    return send_file(certificate.pdf_path, as_attachment=True, 
                    download_name=f'certificate_{certificate_id}.pdf')

@app.route('/sample-csv')
def download_sample_csv():
    sample_path = os.path.join(app.config['UPLOAD_FOLDER'], 'sample_participants.csv')
    csv_processor.generate_sample_csv(sample_path)
    return send_file(sample_path, as_attachment=True, download_name='sample_participants.csv')

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(host='127.0.0.1', port=5000, debug=False)
