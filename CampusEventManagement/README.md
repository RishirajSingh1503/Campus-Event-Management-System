# Campus Event Management Platform

## Overview

The Campus Event Management Platform is a comprehensive solution for managing campus events across multiple colleges. It provides an admin web portal for staff to create and manage events, and a student application for browsing events, registering, marking attendance, and providing feedback.

## Features

### Admin Web Portal
- Create and manage events
- View registrations and attendance
- Generate reports on event popularity, student participation, and feedback
- Manage users and colleges

### Student Application
- Browse and search for events
- Register for events
- Mark attendance at events
- Submit feedback for attended events
- View personal event history

### Reporting
- Event popularity reports
- Student participation statistics
- Average feedback ratings
- Top active students
- Event type analysis

## Technology Stack

- **Backend**: Flask with SQLAlchemy
- **Database**: SQLite (development) / PostgreSQL (production)
- **Authentication**: JWT-based authentication
- **API**: RESTful API with JSON responses

## Setup Instructions

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)
- Virtual environment (recommended)

### Installation

1. Clone the repository
   ```
   git clone <repository-url>
   cd CampusEventManagement
   ```

2. Create and activate a virtual environment
   ```
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install dependencies
   ```
   pip install -r requirements.txt
   ```

4. Initialize the database
   ```
   flask db init
   flask db migrate -m "Initial migration"
   flask db upgrade
   ```

5. Run the application
   ```
   python run.py
   ```

6. Access the application
   - Admin portal: http://localhost:5000/admin
   - Student application: http://localhost:5000

### Configuration

The application can be configured by modifying the `config.py` file. Key configuration options include:

- `SECRET_KEY`: Secret key for session management and security
- `SQLALCHEMY_DATABASE_URI`: Database connection URI
- `UPLOAD_FOLDER`: Directory for uploaded files
- `ADMIN_USERNAME` and `ADMIN_PASSWORD`: Default admin credentials

## API Documentation

The API documentation is available in the `docs/api_specifications.md` file. It provides detailed information about the available endpoints, request/response formats, and authentication requirements.

## Database Schema

The database schema is documented in the `docs/er_diagram.svg` file. It shows the relationships between the different entities in the system.

## Report Queries

SQL queries for generating reports are available in the `docs/report_queries.sql` file. These queries can be used to extract insights from the database.

## Design Document

The design document is available in the `docs/design_document.md` file. It provides detailed information about the system architecture, assumptions, workflows, and edge cases.

## License

[Specify the license here]

## Acknowledgements

[Add any acknowledgements here]