from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from flask_bcrypt import generate_password_hash, check_password_hash
from datetime import datetime

db = SQLAlchemy()

class User(db.Model, UserMixin):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    employee_id = db.Column(db.String(20), unique=True, nullable=False)
    role = db.Column(db.String(20), nullable=False) # 'doctor' or 'nurse'
    password_hash = db.Column(db.String(256), nullable=False)
    first_name = db.Column(db.String(50))
    last_name = db.Column(db.String(50))

    def set_password(self, password):
        self.password_hash = generate_password_hash(password).decode('utf-8')
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

class Patient(db.Model):
    __tablename__ = 'patients'
    id = db.Column(db.Integer, primary_key=True)
    first_name = db.Column(db.String(50), nullable=False)
    last_name = db.Column(db.String(50), nullable=False)
    age = db.Column(db.Integer)
    sex = db.Column(db.String(10))
    language = db.Column(db.String(20))
    email = db.Column(db.String(100))

    def to_dict(self):
        return {
            'id': self.id,
            'name': f"{self.first_name} {self.last_name}",
            'age': self.age,
            'sex': self.sex,
            'language': self.language,
            'email': self.email
        }

class MedicalNote(db.Model):
    __tablename__ = 'medical_notes'
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('patients.id'), nullable=False)
    
    # Nurse Data
    triage_vitals = db.Column(db.Text)
    triage_symptoms = db.Column(db.Text)
    
    # Doctor Data
    doctor_notes = db.Column(db.Text) # The raw dictation
    
    # AI Data
    ai_emr_text = db.Column(db.Text)
    ai_summary_text = db.Column(db.Text)
    audio_file_path = db.Column(db.String(200))
    
    status = db.Column(db.String(20), default='Review')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    patient = db.relationship('Patient', backref='notes')