'''main module, Tie it all together'''

from flask import Flask, jsonify, request, render_template
from flask_cors import CORS
from flask_login import LoginManager, login_user, login_required, current_user
from flask_bcrypt import Bcrypt
from models import db, User, Patient, MedicalNote
from routes.nurse_routes import nurse_bp
from routes.doctors_routes import doctor_bp


def create_app():
    app = Flask(__name__)
    
    # Config
    app.config['SECRET_KEY'] = 'hackathon_secret'
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///mediclinic.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    # Init
    db.init_app(app)
    bcrypt = Bcrypt(app)
    CORS(app, supports_credentials=True)

    # Login Setup
    login_manager = LoginManager()
    login_manager.init_app(app)
    
    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(User, int(user_id))
        
        #return User.query.get(int(user_id))
    
    # Register Routes
    app.register_blueprint(nurse_bp)
    app.register_blueprint(doctor_bp)

    # Login Endpoint (Shared)
    @app.route('/api/login', methods=['POST'])
    def login():
        data = request.json
        user = User.query.filter_by(employee_id=data['employee_id']).first()
        if user and user.check_password(data['password']):
            login_user(user)
            return jsonify({'success': True, 'role': user.role, 'name': user.first_name})
        return jsonify({'success': False, 'error': 'Invalid Credentials'}), 401

    # Database Seeder (Run once)
    with app.app_context():
        db.create_all()
        if not User.query.first():
            # Create Staff
            doc = User(employee_id="DOC1", role="doctor", first_name="John", last_name="Doe")
            doc.set_password("pass")
            nurse = User(employee_id="NUR1", role="nurse", first_name="Joy", last_name="Smith")
            nurse.set_password("pass")
            db.session.add_all([doc, nurse])
            db.session.commit()
            print("✅ Database Seeded: DOC1/pass, NUR1/pass")

    # --- NEW FRONTEND ROUTES ---
    @app.route('/')
    def index():
        return render_template('login.html')

    @app.route('/nurse_view')
    def nurse_dashboard():
        return render_template('nurse.html')

    @app.route('/doctor_view')
    def doctor_dashboard():
        return render_template('doctor.html')

    return app


if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, port=5000, host='0.0.0.0')