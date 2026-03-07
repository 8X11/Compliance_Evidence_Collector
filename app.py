from flask import Flask, render_template, request, jsonify, send_file, session, redirect, url_for
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from datetime import datetime, timedelta
import os
import json
import hashlib
import importlib
from dotenv import load_dotenv
from config import Config
from models import db, Framework, Control, Evidence
import werkzeug.utils
from sqlalchemy import text
from collectors import auto_register_collectors, get_available_collectors, get_default_collector

load_dotenv()

app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)

ADMIN_USERNAME = os.getenv('ADMIN_USERNAME', 'admin')
ADMIN_PASSWORD = os.getenv('ADMIN_PASSWORD', 'admin')

def login_required(f):
    from functools import wraps
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'logged_in' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

collector_modules = {}

def load_collector_modules():
    global collector_modules
    collector_modules.clear()
    
    auto_register_collectors()
    from collectors import COLLECTORS
    collector_modules.update(COLLECTORS)

load_collector_modules()

scheduler = BackgroundScheduler()

scheduler.start()

def schedule_collector_jobs():
    controls = Control.query.all()
    
    for control in controls:
        if control.evidence_frequency_days <= 7:
            scheduler.add_job(
                func=run_scheduled_collector,
                trigger=CronTrigger(hour=2, minute=0),
                args=[control.id],
                id=f"daily_{control.id}",
                replace_existing=True
            )
        elif control.evidence_frequency_days <= 30:
            scheduler.add_job(
                func=run_scheduled_collector,
                trigger=CronTrigger(day_of_week='mon', hour=3, minute=0),
                args=[control.id],
                id=f"weekly_{control.id}",
                replace_existing=True
            )
        else:
            scheduler.add_job(
                func=run_scheduled_collector,
                trigger=CronTrigger(day=1, hour=4, minute=0),
                args=[control.id],
                id=f"monthly_{control.id}",
                replace_existing=True
            )

def run_collector(collector_name, control_id):
    try:
        if collector_name not in collector_modules:
            available = list(collector_modules.keys())
            raise KeyError(f"Collector '{collector_name}' not found. Available collectors: {available}")
        
        data = collector_modules[collector_name].collect()
        data_json = json.dumps(data)
        
        hash_value = hashlib.sha256(data_json.encode()).hexdigest()
        collection_timestamp = datetime.utcnow()
        
        evidence = Evidence(
            control_id=control_id,
            collector_name=collector_name,
            data_json=data_json,
            hash_value=hash_value,
            collected_at=collection_timestamp
        )
        db.session.add(evidence)
        db.session.commit()
        
        return {
            "status": "success",
            "evidence_id": evidence.id,
            "hash": hash_value,
            "collected_at": collection_timestamp.isoformat()
        }
    except KeyError as error:
        db.session.rollback()
        return {
            "status": "error",
            "error": str(error),
            "available_collectors": list(collector_modules.keys())
        }
    except Exception as error:
        db.session.rollback()
        raise error

def run_scheduled_collector(control_id):
    try:
        control = db.session.get(Control, control_id)
        if not control:
            return
        
        collector_name = get_default_collector(control.description)
        
        result = run_collector(collector_name, control.id)
        
    except Exception as error:
        pass

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            session['logged_in'] = True
            session['username'] = username
            return redirect(url_for('dashboard'))
        else:
            return render_template('login.html', error='Invalid credentials')
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

@app.route('/')
@login_required
def dashboard():
    return render_template('index.html')

@app.route('/api/collectors')
@login_required
def get_collectors():
    try:
        available = list(collector_modules.keys())
        return jsonify({
            "available_collectors": available,
            "total_count": len(available),
            "default_mappings": {
                "database_related": "database_backup",
                "access_security": "access_logs"
            }
        })
    except Exception as error:
        return jsonify({"error": str(error)}), 500

@app.route('/api/trigger_collector', methods=['POST'])
@login_required
def trigger_collector():
    data = request.json
    collector_name = data.get('collector_name')
    
    if not collector_name:
        return jsonify({"error": "collector_name is required"}), 400
    
    try:
        control = Control.query.first()
        if not control:
            return jsonify({"error": "No controls found in the system"}), 400
        
        result = run_collector(collector_name, control.id)
        
        if result.get("status") == "error":
            return jsonify(result), 400
        
        return jsonify(result)
        
    except Exception as error:
        db.session.rollback()
        return jsonify({"error": str(error)}), 500

@app.route('/api/evidence')
@login_required
def get_evidence():
    evidence_items = Evidence.query.order_by(Evidence.collected_at.desc()).all()
    
    return jsonify({
        "evidence": [
            {
                "id": e.id,
                "collector_name": e.collector_name,
                "control_id": e.control_id,
                "preview": e.data_json[:100] + "..." if len(e.data_json) > 100 else e.data_json,
                "hash": e.hash_value,
                "collected_at": e.collected_at.isoformat(),
            } for e in evidence_items
        ]
    })

@app.route('/api/verify_evidence/<int:evidence_id>', methods=['GET'])
@login_required
def verify_evidence(evidence_id):
    evidence = db.session.get(Evidence, evidence_id)
    
    if not evidence:
        return jsonify({"error": "Evidence not found"}), 404
    
    is_valid = evidence.verify_integrity()
    
    return jsonify({
        "evidence_id": evidence_id,
        "hash_valid": is_valid,
        "stored_hash": evidence.hash_value,
        "collector_name": evidence.collector_name,
        "collected_at": evidence.collected_at.isoformat()
    })

@app.route('/api/upload_collector', methods=['POST'])
@login_required
def upload_collector():
    if 'collector_file' not in request.files:
        return jsonify({"error": "No file provided"}), 400
    
    file = request.files['collector_file']
    collector_name = request.form.get('collector_name', file.filename)
    
    if file.filename == '':
        return jsonify({"error": "No file selected"}), 400
    
    if file and file.filename.endswith('.py'):
        filename = werkzeug.utils.secure_filename(file.filename)
        file_path = os.path.join('collectors', filename)
        file.save(file_path)
        
        load_collector_modules()
        
        return jsonify({
            "status": "success",
            "collector_name": collector_name,
            "file": filename
        })
    else:
        return jsonify({"error": "Only Python files (.py) are supported"}), 400

@app.route('/api/audit_readiness')
@login_required
def audit_readiness():
    controls = Control.query.all()
    
    total_controls = len(controls)
    fresh_evidence_count = 0
    control_status = []
    
    thirty_days_ago = datetime.utcnow() - timedelta(days=30)
    
    for control in controls:
        latest_evidence = Evidence.query.filter_by(control_id=control.id).order_by(Evidence.collected_at.desc()).first()
        
        if latest_evidence and latest_evidence.collected_at > thirty_days_ago:
            fresh_evidence_count += 1
            status = "fresh"
            days_old = (datetime.utcnow() - latest_evidence.collected_at).days
        else:
            status = "stale"
            days_old = None
            if latest_evidence:
                days_old = (datetime.utcnow() - latest_evidence.collected_at).days
        
        control_status.append({
            "control_id": control.id,
            "control_code": control.control_code,
            "description": control.description,
            "status": status,
            "days_old": days_old,
            "last_evidence": latest_evidence.collected_at.isoformat() if latest_evidence else None
        })
    
    readiness_percentage = (fresh_evidence_count / total_controls * 100) if total_controls > 0 else 0
    
    return jsonify({
        "audit_readiness_percentage": round(readiness_percentage, 2),
        "total_controls": total_controls,
        "fresh_evidence_count": fresh_evidence_count,
        "stale_evidence_count": total_controls - fresh_evidence_count,
        "control_status": control_status,
        "readiness_threshold_days": 30
    })

@app.route('/api/reports', methods=['POST'])
@login_required
def generate_report():
    report_type = request.json.get('type', 'compliance')
    evidence_ids = request.json.get('evidence_ids')
    
    if evidence_ids:
        evidence_items = Evidence.query.filter(Evidence.id.in_(evidence_ids)).all()
    else:
        evidence_items = Evidence.query.all()
    
    data = {
        "report_type": report_type,
        "generated_at": datetime.utcnow().isoformat(),
        "evidence_summary": [
            {
                "collector_name": e.collector_name,
                "control_id": e.control_id,
                "hash": e.hash_value,
                "collected_at": e.collected_at.isoformat(),
                "data_preview": e.data_json[:100] + "..." if len(e.data_json) > 100 else e.data_json
            }
            for e in evidence_items
        ],
        "selected_evidence_count": len(evidence_items),
        "total_evidence_count": Evidence.query.count()
    }
    
    if request.json.get('format') == 'html':
        filename = f"compliance_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html"
        file_path = os.path.join('reports', filename)
        
        os.makedirs('reports', exist_ok=True)
        
        controls = Control.query.all()
        for control in controls:
            control.last_evidence = None
            for e in evidence_items:
                if e.control_id == control.id:
                    control.last_evidence = e.collected_at.strftime('%Y-%m-%d')
                    break
        
        html_content = render_template('report_template.html',
            report_type=data['report_type'],
            generated_at=data['generated_at'][:19].replace('T', ' '),
            evidence_items=evidence_items,
            controls=controls,
            collectors_count=len(set(e.collector_name for e in evidence_items))
        )
        
        with open(file_path, 'w') as f:
            f.write(html_content)
        
        return send_file(file_path, as_attachment=True, download_name=filename)
    
    return jsonify(data)

if __name__ == '__main__':
    import time
    
    max_retries = 10
    for i in range(max_retries):
        try:
            with app.app_context():
                db.session.execute(text("SELECT 1"))
                break
        except Exception as e:
            if i == max_retries - 1:
                print(f"Could not connect to database after {max_retries} attempts")
                print(f"Error: {e}")
            else:
                print(f"Waiting for database... attempt {i+1}/{max_retries}")
                time.sleep(2)
    
    with app.app_context():
        try:
            db.create_all()
            from models import Framework
            if not Framework.query.first():
                print("Database is empty - running automatic initialization...")
                from init import create_directories, setup_database_extensions, load_collectors, init_compliance_frameworks, verify_system
                
                create_directories()
                setup_database_extensions()
                load_collectors()
                init_compliance_frameworks()
                verify_system()
                print("Database initialization completed")
            else:
                load_collector_modules()
                schedule_collector_jobs()
        except Exception as e:
            print(f"Database warning: {e}")
    
    app.run(debug=False, host='0.0.0.0', port=5000)
