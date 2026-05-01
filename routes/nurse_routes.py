'''Nurse logs in, fills form, saves patient to DB.'''

from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user
from models import db, Patient, MedicalNote

nurse_bp = Blueprint('nurse', __name__)

@nurse_bp.route('/api/nurse/triage', methods=['POST'])
@login_required # <--- Security!
def submit_triage():
    if current_user.role != 'nurse':
        return jsonify({'error': 'Unauthorized'}), 403
        
    data = request.json
    
    # 1. Create Patient
    new_patient = Patient(
        first_name=data['name'].split(" ")[0],
        last_name=data['name'].split(" ")[-1] if " " in data['name'] else "Unknown",
        age=data['age'],
        sex=data['sex'],
        language=data['language'],
        email=data['email']
    )
    db.session.add(new_patient)
    db.session.commit() # Commit to get the ID
    
    # 2. Create Note
    new_note = MedicalNote(
        patient_id=new_patient.id,
        triage_vitals=data['vitals'],
        triage_symptoms=data['complaint'],
        status='Review'
    )
    db.session.add(new_note)
    db.session.commit()
    
    return jsonify({'success': True, 'note_id': new_note.id})