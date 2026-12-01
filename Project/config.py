import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'daa-capstone-3d-printer-queue-secret-key-2026')
    db_file = os.path.join(BASE_DIR, 'printer_queue.db').replace('\\', '/')
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or f"sqlite:///{db_file}"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {
        'connect_args': {'check_same_thread': False}
    }
    
    # Simulation settings
    SIMULATION_INTERVAL_SEC = 1.0   # Background ticker frequency (seconds)
    DEFAULT_SPEED_MULTIPLIER = 30.0 # 1 real second = 30 simulated seconds (2 real secs = 1 print minute)
    
    # Team Metadata for Capstone Presentation
    PROJECT_TITLE = "3D Printer Queue Manager"
    TEAM_MEMBERS = [
        {"name": "POLNATI ABHIRAMA KRISHNA", "role": "Greedy Algorithm & Backend Engine"},
        {"name": "OBILI SAI NIKIL", "role": "Database Schema & Simulation Controller"},
        {"name": "PRANAV A S", "role": "Full-Stack Architecture & Real-Time Queue"},
        {"name": "192524281", "role": "Data Analytics & Algorithm Visualization"}
    ]
