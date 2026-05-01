from flask import Blueprint, request, jsonify, render_template, url_for
from flask_login import login_required, current_user
from models import db, MedicalNote, Patient

# --- SERVICES IMPORT ---
# Ensure these filenames match exactly what is in your /services folder
from services.ai_service import summarize_emr, generate_patient_summary
from services.audio_service import generate_voice_note
from services.translate_service import translate_content
from services.email_service import send_email

doctor_bp = Blueprint('doctor', __name__)

# --- 1. GET PATIENT DETAILS (For Workspace) ---
@doctor_bp.route('/api/doctor/get_patient', methods=['POST'])
@login_required
def get_patient():
    # Helper to prevent crash if ID is missing
    if not request.json or 'note_id' not in request.json:
        return jsonify({'found': False})

    note = MedicalNote.query.get(request.json['note_id'])
    if not note:
        return jsonify({'found': False})
        
    return jsonify({
        'found': True,
        'name': f"{note.patient.first_name} {note.patient.last_name}",
        'vitals': note.triage_vitals,
        'complaint': note.triage_symptoms,
        'status': note.status,
        'emr_notes': note.ai_emr_text
    })

# --- 2. STEP 1: GENERATE DRAFT (AI Only) ---
@doctor_bp.route('/api/doctor/generate_draft', methods=['POST'])
@login_required
def generate_draft():
    """
    Takes raw notes, runs AI to create EMR, but DOES NOT finalize/email.
    Redirects doctor to the Review Page.
    """
    data = request.json
    note = MedicalNote.query.get(data['note_id'])
    patient = note.patient
    
    # 1. Save Raw Doctor Input
    note.doctor_notes = data['doctor_notes']
    
    # 2. Run ONLY the EMR Generation AI
    # Combine Vitals AND Symptoms so the AI sees the full Nurse report
    nurse_data_combined = f"Vitals: {note.triage_vitals}\nSymptoms: {note.triage_symptoms}"
    generated_emr = summarize_emr(nurse_data_combined, note.doctor_notes, patient.to_dict())
    
    # 3. Save Draft to DB
    note.ai_emr_text = generated_emr
    note.status = 'Draft_Review' # Mark as pending review
    db.session.commit()
    
    # 4. Return the Redirect URL
    return jsonify({
        'success': True, 
        'redirect_url': url_for('doctor.review_emr_page', note_id=note.id)
    })

# --- 3. STEP 2: RENDER REVIEW PAGE (HTML) ---
@doctor_bp.route('/doctor/review/<int:note_id>')
@login_required
def review_emr_page(note_id):
    """
    Serves the HTML page where the doctor edits the EMR.
    """
    note = MedicalNote.query.get_or_404(note_id)
    patient = note.patient
    return render_template('emr_review.html', note=note, patient=patient)

# --- 4. STEP 3: FINALIZE & SEND (The "Publish" Button) ---
@doctor_bp.route('/api/doctor/finalize', methods=['POST'])
@login_required
def finalize_consult():
    """
    Takes the EDITED EMR text, saves it, and runs the expensive stuff (Audio/Email).
    """
    data = request.json
    note = MedicalNote.query.get(data['note_id'])
    patient = note.patient
    
    # 1. Save the Human-Edited EMR
    note.ai_emr_text = data['final_emr_text']
    
    # 2. Run Downstream Tasks (Summary, Translation, Audio)
    # Generate summary based on the FINAL EMR text
    eng_summary = generate_patient_summary(note.ai_emr_text)
    
    trans_summary = translate_content(eng_summary, patient.language)
    note.ai_summary_text = trans_summary
    
    # Generate Audio
    note.audio_file_path = generate_voice_note(trans_summary, patient.language, note.id)
    
    # 3. Mark Complete & Save
    note.status = 'Complete'
    db.session.commit()
    
    # 4. Send Email
    send_email(patient.email, patient.first_name, trans_summary, note.audio_file_path)
    
    # 5. Redirect to the Final View Page
    return jsonify({
        'success': True, 
        'redirect_url': url_for('doctor.view_final_emr', note_id=note.id)
    })

# --- 5. STEP 4: READ-ONLY FINAL VIEW ---
@doctor_bp.route('/doctor/view_final/<int:note_id>')
@login_required
def view_final_emr(note_id):
    """
    Shows the locked, final EMR.
    """
    note = MedicalNote.query.get_or_404(note_id)
    patient = note.patient
    return render_template('emr_final_view.html', note=note, patient=patient)

# --- 6. GET QUEUE (For Left Sidebar) ---
@doctor_bp.route('/api/doctor/queue', methods=['GET'])
@login_required
def get_queue():
    # Fetch all notes waiting in 'Review' or 'Draft_Review' status
    queue = db.session.query(MedicalNote, Patient)\
        .join(Patient, MedicalNote.patient_id == Patient.id)\
        .filter(MedicalNote.status.in_(['Review', 'Draft_Review']))\
        .all()
        
    output = []
    for note, patient in queue:
        output.append({
            'note_id': note.id,
            'name': f"{patient.first_name} {patient.last_name}",
            'wait_time': note.created_at.strftime("%H:%M"),
            'symptom_short': (note.triage_symptoms[:30] + "...") if note.triage_symptoms else "No symptoms listed"
        })
        
    return jsonify(output)