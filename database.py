import sqlite3
from config import DB_NAME

'''Handle connections and create the specific table structure for
 the Nurse->Doctor flow.'''

def get_db_connection():
    conn = sqlite3.connect(DB_NAME, check_same_thread=False)
    conn.row_factory = sqlite3.Row # Allows accessing columns by name
    return conn

def init_db():
    conn = get_db_connection()
    c = conn.cursor()
    
    # 1. Patients Table (Demographics)
    c.execute('''CREATE TABLE IF NOT EXISTS patients (
        id INTEGER PRIMARY KEY,
        name TEXT,
        email TEXT,
        age INTEGER,
        sex TEXT,
        language TEXT
    )''')
    
    # 2. Notes Table (The Clinical Record)
    # Note the separation of 'triage_data' (Nurse) and 'doctor_notes' (Doctor)
    c.execute('''CREATE TABLE IF NOT EXISTS notes (
        id INTEGER PRIMARY KEY,
        patient_id INTEGER,
        
        -- Nurse Input
        triage_vitals TEXT,
        triage_complaint TEXT,
        
        -- Doctor Input
        doctor_notes TEXT,
        
        -- AI Outputs
        emr_notes TEXT,
        patient_summary TEXT,
        audio_filepath TEXT,
        
        -- Metadata
        status TEXT DEFAULT 'Draft', -- 'Draft' -> 'Final'
        visit_date TEXT,
        FOREIGN KEY(patient_id) REFERENCES patients(id)
    )''')
    
    conn.commit()
    conn.close()
    print("✅ Database Initialized")

if __name__ == "__main__":
    init_db()