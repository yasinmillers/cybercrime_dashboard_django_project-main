# Cybercrime Dashboard Django Project

A Django web application for tracking cyber-crime complaints. Users can register, submit complaints with evidence, and track their status. Investigators can review and update complaint statuses.

## Features

- **User Registration/Login**: Custom user model with registration and authentication.
- **Complaint Submission**: Submit cyber-crime complaints with details, evidence uploads, and automatic hashing (MD5/SHA256).
- **Complaint Tracking**: Victims can track status changes through a timeline view.
- **Investigator Dashboard**: Superusers/investigators can review, assign priorities, and update statuses.
- **Case Management**: Assign cases, add investigation notes, upload forensic reports, and close cases.
- **Dashboard Statistics**: Charts showing complaint statistics by type, status, and priority.
- **File Uploads**: Secure evidence and forensic report uploads with integrity verification.

## Investigator Features

Investigators (superusers) can:

- **Review All Cases**: View all complaints with filtering (My Cases, Unassigned, All)
- **Assign Cases**: Quick "Assign to Me" button or assign to other investigators
- **Update Case Details**: Change priority, status, and add investigation notes
- **Upload Forensic Reports**: Attach multiple forensic reports with titles and notes
- **Close Cases**: Set status to "Resolved" to close investigations
- **Track Status Changes**: Automatic logging of all status updates with timestamps

## Quick Setup

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Apply Migrations**:
   ```bash
   python manage.py migrate
   ```

3. **Create Superuser** (for investigator access):
   ```bash
   python manage.py createsuperuser
   ```

4. **Run Server**:
   ```bash
   python manage.py runserver
   ```

5. **Access the App**:
   - Open http://127.0.0.1:8000 in your browser
   - Register a new user or login as superuser

## Project Structure

- `apps/accounts/`: User registration and authentication
- `apps/complaints/`: Complaint models, forms, views, and utilities
- `apps/dashboard/`: Statistics and chart generation
- `templates/`: HTML templates with Bootstrap styling
- `cybercrime_dashboard/`: Django settings and URL configuration

## Key Models

- **Complaint**: Main model with case ID, details, evidence, status, priority
- **StatusChange**: Audit trail for status updates with timestamps and notes
- **User**: Custom user model (extends Django's AbstractUser)

## Development Notes

- Uses SQLite for development database
- Media files served in development mode
- Chart.js for dashboard visualizations
- Flatpickr for date/time inputs
- Pillow for image processing

## Testing

Run tests with:
```bash
python manage.py test apps.complaints
```