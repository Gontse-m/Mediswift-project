# MediSwift - Healthcare EMR & Consultation Platform

A modern healthcare application that streamlines patient care through digital triage, AI-powered documentation, and voice-enabled consultations.

## 📋 Table of Contents

- [Quick Start Setup](#-quick-start-setup)
  - [Prerequisites](#prerequisites)
  - [1. Create Python Virtual Environment](#1-create-python-virtual-environment)
  - [2. Install Dependencies](#2-install-dependencies)
  - [3. Configure API Keys & Environment](#3-configure-api-keys--environment)
  - [4. Run the Application](#4-run-the-application)
- [Features](#features)
- [Project Structure](#project-structure)
- [Mobile Access with ngrok](#mobile-access-with-ngrok)
- [API Endpoints](#api-endpoints)
- [User Roles](#user-roles)
- [Technologies Used](#technologies-used)
- [Known Issues](#known-issues)
- [Troubleshooting](#troubleshooting)

## ⚡ Quick Start Setup

### Prerequisites

Before installing, ensure you have:

- **Python 3.8+** installed on your system
- **pip** (Python package manager)
- **Git** (optional, for version control)
- **Groq API Key** - Required for AI-powered features
  - Get it from [console.groq.com](https://console.groq.com)

### 1. Create Python Virtual Environment

A virtual environment isolates project dependencies from your system Python installation.

**Windows (PowerShell):**
```powershell
# Navigate to project directory
cd path\to\MediSwift

# Create virtual environment
python -m venv venv

# Activate virtual environment
.\venv\Scripts\Activate.ps1

# If you encounter execution policy error, run:
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

**Mac/Linux (Bash):**
```bash
cd path/to/MediSwift
python3 -m venv venv
source venv/bin/activate
```

### 2. Install Dependencies

Once your virtual environment is activated, install all required packages from `requirements.txt`:

```bash
pip install -r requirements.txt
```

**What gets installed:**
- `flask` - Web framework for building the API
- `flask-cors` - Cross-Origin Resource Sharing support
- `flask-sqlalchemy` - ORM for database operations
- `flask-login` - User session management
- `flask-bcrypt` - Password hashing
- `requests` - HTTP client for API calls
- `edge-tts` - Text-to-Speech engine
- `deep-translator` - Multi-language translation
- `asyncio` - Asynchronous I/O support
- `python-dotenv` - Environment variable management (optional but recommended)

### 3. Configure API Keys & Environment

Create or update the `config.py` file with your API credentials:

```python
# config.py
GROQ_API_KEY = "[INSERT API KEY]"  # <-- REQUIRED: Add your Groq API key here
GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"

# Optional: Email configuration
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587
SENDER_EMAIL = "your_email@gmail.com"
SENDER_PASSWORD = "your_app_password"
```

**To get your Groq API key (REQUIRED):**
1. Visit [console.groq.com](https://console.groq.com)
2. Sign up or log in with your account
3. Navigate to the API keys section in your dashboard
4. Generate a new API key
5. Copy the key and replace `[INSERT API KEY]` in `config.py`
6. Save the file

**⚠️ Important:** The application will not function without a valid Groq API key. This key is used for AI-powered EMR generation and medical documentation summarization.

### 4. Run the Application

**Windows (PowerShell):**
```powershell
# Ensure virtual environment is activated
.\venv\Scripts\Activate.ps1

# Run the Flask application
python app.py
```

**Mac/Linux (Bash):**
```bash
source venv/bin/activate
python app.py
```

The application will start on `http://localhost:5000`

**Access the application:**
- Login page: `http://localhost:5000/` or `http://localhost:5000/login`
- Nurse dashboard: `http://localhost:5000/nurse`
- Doctor dashboard: `http://localhost:5000/doctor`

**Default Test Credentials:**
- Doctor: `DOC1` / `pass`
- Nurse: `NUR1` / `pass`

---

## ✨ Features

### Core Functionality
- **User Authentication**: Role-based login for healthcare professionals (Doctors & Nurses)
- **Patient Triage**: Nurses collect vitals and symptoms for initial patient assessment
- **Voice Consultation**: Doctors can record voice notes during consultations
- **AI-Powered EMR**: Automatically generates Electronic Medical Records from nurse data and doctor notes using Groq LLaMA API
- **Multi-Language Support**: Translate patient information and documentation across multiple languages
- **Text-to-Speech**: Audio rendering of medical documentation for accessibility
- **Email Integration**: Automated email notifications for patients *(Note: Voice note attachments are not currently supported in emails)*

### Technical Highlights
- RESTful API backend built with Flask
- SQLite database for patient and medical records
- Session-based authentication with Flask-Login
- CORS support for web/mobile clients
- Secure password hashing with bcrypt

## 📁 Project Structure

```
/MediSwift                          <-- ROOT FOLDER
    ├── app.py                      <-- Flask application entry point
    ├── models.py                   <-- Database models (User, Patient, MedicalNote)
    ├── config.py                   <-- Configuration and API keys
    ├── database.py                 <-- Database initialization
    ├── requirements.txt            <-- Python dependencies
    ├── mediclinic.db               <-- SQLite database (auto-created)
    │
    ├── /services/                  <-- Business Logic Modules
    │    ├── ai_service.py          <-- Groq LLaMA EMR & Summary generation
    │    ├── audio_service.py       <-- Text-to-Speech with edge-tts
    │    ├── email_service.py       <-- SMTP email notifications
    │    └── translate_service.py   <-- Multi-language translation
    │
    ├── /routes/                    <-- API Route Handlers
    │    ├── nurse_routes.py        <-- Nurse triage endpoints
    │    └── doctors_routes.py      <-- Doctor consultation endpoints
    │
    └── /templates/                 <-- Frontend HTML Templates
         ├── login.html             <-- User login interface
         ├── nurse.html             <-- Nurse triage form
         ├── doctor.html            <-- Doctor consultation interface
         ├── emr_review.html        <-- EMR review & editing
         └── emr_final_view.html    <-- Final EMR presentation
```

## 📱 Mobile Access with ngrok

To access your local Flask application from mobile devices or external networks, use **ngrok** - a tunneling service that exposes your localhost to the internet.

### Step 1: Download and Install ngrok

**Windows:**
1. Visit [ngrok.com](https://ngrok.com)
2. Sign up for a free account
3. Download the Windows executable
4. Extract it to a folder (e.g., `C:\ngrok`)
5. Add ngrok to your system PATH, or navigate to its folder in PowerShell

**Mac:**
```bash
brew install ngrok
```

**Linux:**
```bash
# Download and extract
wget https://bin.equinox.io/c/bNyj1mQVY4c/ngrok-v3-stable-linux-amd64.zip
unzip ngrok-v3-stable-linux-amd64.zip
sudo mv ngrok /usr/local/bin
```

### Step 2: Create ngrok Account and Authenticate

1. Sign up at [ngrok.com](https://ngrok.com)
2. Go to the **Auth** section in your ngrok dashboard
3. Copy your authentication token
4. Authenticate ngrok with the token:

**Windows (PowerShell):**
```powershell
ngrok config add-authtoken your_auth_token_here
```

**Mac/Linux (Bash):**
```bash
ngrok config add-authtoken your_auth_token_here
```

The token will be stored in your ngrok configuration file.

### Step 3: Start the ngrok Tunnel

1. **Make sure your Flask application is running:**
   ```powershell
   python app.py
   ```
   Flask will start on `http://localhost:5000`

2. **In a new separate terminal/PowerShell window, start ngrok:**
   ```powershell
   ngrok http 5000
   ```

   Or if your app runs on a different port:
   ```powershell
   ngrok http 8000
   ```

### Step 4: Access from Mobile Device

After starting ngrok, you'll see output like:

```
Session Status                online                                   
Session Expires               1 hour, 59 minutes
Version                       3.x.x
Forwarding                    https://abc123def456.ngrok.io -> http://localhost:5000
Connections                   0/100
```

**On your mobile device or any external device:**
- Open a web browser
- Navigate to: `https://abc123def456.ngrok.io` (use the URL shown in ngrok)
- Log in with nurse or doctor credentials
- The application will work exactly as on localhost

**Important ngrok Notes:**
- The ngrok URL changes every time unless you have a premium account with static domains
- Keep the ngrok terminal window open while accessing from mobile
- Your Flask application must be running simultaneously
- Both Flask and ngrok must be active for mobile access to work
- HTTPS is automatically enabled by ngrok (secure connection)
- Access the ngrok dashboard at `http://localhost:4040` to monitor requests

**⚠️ CRITICAL: Separate Terminals Required**

Flask and ngrok MUST be run in separate terminal windows. They cannot share the same terminal.

**ngrok Workflow:**
```
Terminal 1 (Keep open): python app.py              (Flask running on localhost:5000)
Terminal 2 (Keep open): ngrok http 5000            (Create public tunnel)
Mobile Browser:         https://abc123def456.ngrok.io  (Access from anywhere)
```

**Proper Setup Steps:**
1. Open first PowerShell window → Navigate to project folder → Activate virtual environment → Run `python app.py`
2. Open second PowerShell window (separately) → Run `ngrok http 5000` 
3. Keep both terminals open and running
4. Use the ngrok URL from Terminal 2 on your mobile device
5. Both terminals must stay open for the application to be accessible

## 🔑 Default Test Credentials

The application automatically creates test user accounts on first run:

```
Nurse Account:
  Employee ID: N001
  Password: nurse123

Doctor Account:
  Employee ID: D001
  Password: doctor123
```

Use these to test both the nurse triage workflow and doctor consultation interface.

## 🔌 API Endpoints

### Authentication
- `POST /api/login` - User login with employee_id and password

### Nurse Routes
- `POST /api/nurse/triage` - Submit patient triage data (vitals and symptoms)
- `GET /api/nurse/patients` - List all patients
- `GET /api/nurse/patient/<id>` - Get patient details

### Doctor Routes
- `POST /api/doctor/consult` - Submit doctor consultation notes
- `GET /api/doctor/patients` - List patients available for consultation
- `POST /api/doctor/generate-emr` - Generate AI-powered EMR from collected data
- `POST /api/doctor/translate` - Translate medical notes to other languages
- `POST /api/doctor/audio` - Generate speech audio from text documentation

## 👥 User Roles

### Nurse
- Access patient triage form
- Record vital signs (Blood Pressure, Heart Rate, Temperature, etc.)
- Document initial symptoms and chief complaints
- Submit patient information to database
- View patient history

### Doctor
- Review patient cases submitted by nurses
- Record voice or text consultation notes
- Trigger AI-powered EMR generation from combined nurse + doctor data
- Review, edit, and finalize medical records
- Access translation services for multi-lingual documentation
- Generate audio files from medical notes
- Access complete patient history

## 🛠 Technologies Used

**Backend:**
- **Flask** 2.x - Python web framework for building REST APIs
- **SQLAlchemy** - ORM for database modeling and operations
- **SQLite** - Lightweight embedded database
- **Flask-Login** - Session management and user authentication
- **Flask-Bcrypt** - Secure password hashing and verification

**AI & NLP Services:**
- **Groq API** - Cloud-based LLaMA model for EMR generation and summarization
- **Deep Translator** - Multi-language translation API integration
- **Edge-TTS** - Text-to-Speech conversion with multiple voice options

**Frontend:**
- **HTML5** - Markup structure
- **CSS** - Styling (Bootstrap/Tailwind if used)
- **JavaScript** - Interactivity and client-side logic

**Security:**
- **CORS** - Cross-origin request handling for API security
- **bcrypt** - Industry-standard password encryption
- **Flask-Login** - Session-based user authentication and access control

## ⚠️ Known Issues

### Doctor/Nurse Surname Not Stored in Database
**Status:** Unresolved - Out of Time

The `last_name` field for doctors and nurses is not being persisted to the database during user creation in `app.py`. While the `User` model includes both `first_name` and `last_name` fields, the database seeder only populates `first_name`.

**Location:** `app.py` lines 56-58

**Impact:** User profiles only display the first name; surname information is missing from medical records.

**Recommended Fix:** Update the User instantiation in the database seeder to include `last_name`:
```python
doc = User(employee_id="DOC1", role="doctor", first_name="John", last_name="Doe")
nurse = User(employee_id="NUR1", role="nurse", first_name="Joy", last_name="Smith")
```

Additionally, update the login endpoint response to return both first and last name.

---

## 🐛 Troubleshooting

### Virtual Environment Issues
If you get PowerShell execution policy errors:

```powershell
# Allow script execution for current user
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser

# Confirm by typing: Y
```

### ngrok Connection Issues
- Verify Flask is running before starting ngrok
- Ensure your ngrok auth token is valid (regenerate in dashboard if needed)
- Check that firewall isn't blocking localhost access
- View ngrok logs at `http://localhost:4040`

### API Key Errors
- Verify `GROQ_API_KEY` is correctly set in `config.py`
- Check that the API key hasn't expired in your Groq dashboard
- Ensure you have sufficient API quota remaining
- Test the key directly in the Groq console

### Database Issues
If the database gets corrupted or you want to reset:

```powershell
# Delete the database file
Remove-Item mediclinic.db

# Run app again to recreate and reseed database
python app.py
```

## 📝 License

This project is part of a healthcare initiative. For licensing details, contact the development team.

## 🤝 Support

For issues, questions, or contributions, please contact the development team or open an issue in the project repository.
