'''Handle all Llama interactions (EMR & Summary).'''

import requests
from config import GROQ_API_KEY, GROQ_API_URL
from datetime import datetime
import re

def summarize_emr(nurse_data, doctor_notes, patient_info):
    """
    Combines Nurse Vitals + Doctor Notes to create the official EMR.
    """
    visit_date = datetime.now().strftime("%Y-%m-%d %H:%M")
    
    # 1. Header
    header = (
        f"**PATIENT:** {patient_info['name']} | "
        f"**AGE:** {patient_info['age']} | "
        f"**SEX:** {patient_info['sex']} | "
        f"**DATE:** {visit_date}\n"
        "***\n" 
    )

    # 2. Combined Context for AI
    combined_text = f"""
    --- NURSE TRIAGE DATA ---
    {nurse_data}
    
    --- PHYSICIAN CONSULTATION NOTES ---
    {doctor_notes}
    """

    # 3. Prompt
    system_instruction = """
    ### ROLE ###
    You are a Senior Clinical Documentation Specialist and Certified Medical Coder.
    Your task is to transform raw, fragmented, or shorthand doctor's dictation into a legally compliant, billing-ready Medical Record.

    ### INPUT PROCESSING RULES (CRITICAL) ###
    - **Expand Shorthand:** The input will be messy, telegraphic, and may contain spelling errors (e.g., "pt c/o ha, throat hurt" -> "The patient complains of cephalalgia and pharyngitis").
    - **Fix Grammar:** You must reconstruct the raw notes into full, grammatically perfect professional sentences.
    - **Context Fusion:** Combine the Nurse Triage Data and the Doctor's Shorthand into a single cohesive narrative.

    ### TERMINOLOGY ENFORCEMENT ###
    - **Strict Clinical Language:** NEVER use layperson terms in the final output.
    - 'Runny nose' -> 'Rhinorrhea'
    - 'Throwing up' -> 'Emesis'
    - 'Flu test pos' -> 'Rapid influenza diagnostic test positive'

    ### FORMATTING RULES ###
    - Use Markdown formatting for all headers (e.g., ## 1. ENCOUNTER SUMMARY).
    - Use Bullet points for lists.
    - Present vitals in a clean, compact list.
    - Maintain a strictly professional, clinical tone.

    ### REQUIRED SECTIONS (STRICT ORDER) ###

    ## 1. ENCOUNTER SUMMARY & CODING 
    (This section automates the billing burden. Must be accurate based on the complexity found in the notes.)
    - **ICD-10 Codes:** (Map symptoms/diagnoses to specific codes, e.g., J09.X2. If uncertain, mark "Review Required".)
    - **CPT/Procedure Codes:** (Assign E/M codes like 99213/99214 based on MDM complexity.)
    - **Complexity:** (Medical Decision Making: Straightforward / Low / Moderate / High)

    ## 2. SUBJECTIVE 
    (Expand the shorthand into a professional narrative of the patient's story, HPI, and chief complaint.)

    ## 3. OBJECTIVE 
    - **Vitals:** (Extract BP, HR, Temp, Weight. Format cleanly. If missing, write "Not Reported".)
    - **Allergies:** (Extract allergies. If none mentioned, write "NKDA".)
    - **Physical Findings:** (Translate raw exam observations into clinical terms. e.g., "chest sounds clear" -> "Lungs clear to auscultation bilaterally, no rales/rhonchi".)

    ## 4. ASSESSMENT
    (Primary diagnosis and differential diagnosis using formal medical names.)

    ## 5. PLAN
    (Medications, Referrals, Lab orders, and Follow-up instructions. Expand abbreviations like 'bid', 'tid', 'po' into full instructions for clarity if needed, or keep standard medical abbreviations if professional.)

    ### QUALITY RULES ###
    - Do not invent vitals or values not present in the text.
    - If a section is not mentioned in the notes, write 'Not Reported'.
    - Do not make suggestions or conclusions outside the scope of the doctor's note.
    """

    payload = {
        "model": "llama-3.3-70b-versatile",
        "messages": [
            {"role": "system", "content": system_instruction},
            {"role": "user", "content": f"--- RAW DATA ---\n{combined_text}"}
        ],
        "temperature": 0.1
    }

    try:
        headers = {"Authorization": f"Bearer {GROQ_API_KEY}", "Content-Type": "application/json"}
        response = requests.post(GROQ_API_URL, json=payload, headers=headers)
        if response.status_code == 200:
            ai_content = response.json()['choices'][0]['message']['content']
            return header + ai_content
        else:
            return f"Error: API Status {response.status_code}"
            
    except Exception as e:
        return f"Error processing EMR: {str(e)}"

def generate_patient_summary(doctor_notes):
    """Simple English summary for the patient — PLAIN TEXT, no bullets for translation."""
    headers = {"Authorization": f"Bearer {GROQ_API_KEY}", "Content-Type": "application/json"}
    system_instruction = """
    You are a kind medical assistant. Write a short, warm summary for the patient in very simple English.
    
    UNBREAKABLE RULES:
    - Never invent information not in the notes.
    - If not mentioned, say: "Not mentioned in today's visit."
    - Output ONLY plain text. NO bullets, NO • symbols, NO markdown. Use colons and new lines only.
    - Use short sentences. One idea per line.
    
    REQUIRED STRUCTURE (plain text only):
    Diagnosis: [simple explanation]
    Medications: [one per line, or "None prescribed today"]
    Next Steps: [one per line]
    
    Example:
    Diagnosis: You have high blood pressure.
    Medications: Take one Coversyl tablet every morning.
    Next Steps: Come back in 2 weeks for a check-up.
    """
    payload = {
        "model": "llama-3.3-70b-versatile",
        "messages": [
            {"role": "system", "content": system_instruction},
            {"role": "user", "content": f"Doctor's notes:\n{doctor_notes}"}
        ],
        "temperature": 0.4,
        "max_tokens": 300
    }
    try:
        response = requests.post(GROQ_API_URL, json=payload, headers=headers, timeout=30)
        response.raise_for_status()
        content = response.json()['choices'][0]['message']['content'].strip()
        # Extra clean: Remove any rogue bullets
        content = re.sub(r'^[•\-\*]\s*', '', content, flags=re.MULTILINE)
        return content
    except Exception as e:
        print(f"❌ Summary Error: {e}")  # Log for debug
        return "Error generating summary. Please contact support."
    
