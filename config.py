import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
    SQLALCHEMY_DATABASE_URI = os.getenv('DATABASE_URL', 'postgresql://compliance_user:compliance_pass@localhost:5432/compliance_db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SCHEDULER_API_ENABLED = True
    SESSION_TIMEOUT = int(os.getenv('SESSION_TIMEOUT', 3600))
    REMEMBER_ME_COOKIE_DURATION = int(os.getenv('REMEMBER_ME_COOKIE_DURATION', 86400))
    DEBUG = os.getenv('DEBUG', 'False').lower() == 'true'
    HOST = os.getenv('HOST', '0.0.0.0')
    PORT = int(os.getenv('PORT', 5000))
    REPORTS_DIR = os.getenv('REPORTS_DIR', 'reports')
    COLLECTORS_DIR = os.getenv('COLLECTORS_DIR', 'collectors')
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    LOG_FILE = os.getenv('LOG_FILE', 'app.log')  