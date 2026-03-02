from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import hashlib

db = SQLAlchemy()

class Framework(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)

class Control(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    framework_id = db.Column(db.Integer, db.ForeignKey('framework.id'), nullable=False)
    control_code = db.Column(db.String(50), nullable=False)
    description = db.Column(db.Text)
    evidence_frequency_days = db.Column(db.Integer, default=30)

class Evidence(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    control_id = db.Column(db.Integer, db.ForeignKey('control.id'), nullable=False)
    collector_name = db.Column(db.String(100), nullable=False)
    data_json = db.Column(db.Text)
    hash_value = db.Column(db.String(64), nullable=False)
    collected_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    
    def verify_integrity(self):
        current_hash = hashlib.sha256(self.data_json.encode()).hexdigest()
        return current_hash == self.hash_value

class Project(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    framework_id = db.Column(db.Integer, db.ForeignKey('framework.id'), nullable=False)

class Report(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    project_id = db.Column(db.Integer, db.ForeignKey('project.id'), nullable=False)
    report_type = db.Column(db.String(50), nullable=False)
    data_json = db.Column(db.Text)
    generated_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    file_path = db.Column(db.String(255))
