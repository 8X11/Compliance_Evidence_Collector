#!/usr/bin/env python3
import os
import sys
from sqlalchemy import text
from app import app, db, load_collector_modules
from models import Framework, Control, Project

collector_modules = {}

def setup_database_extensions():
    try:
        with app.app_context():
            with db.engine.connect() as conn:
                conn.execute(text("CREATE EXTENSION IF NOT EXISTS \"uuid-ossp\""))
                conn.execute(text("SET client_encoding = 'UTF8'"))
                conn.execute(text("SET timezone = 'UTC'"))
                conn.commit()
                print("Database extensions configured")
    except Exception as e:
        print(f"Database setup warning: {e}")

def create_directories():
    directories = ['reports', 'collectors', 'instance']
    
    for directory in directories:
        try:
            os.makedirs(directory, exist_ok=True)
            print(f"Directory '{directory}' ready")
        except Exception as e:
            print(f"Directory creation warning for '{directory}': {e}")

def load_collectors():
    try:
        with app.app_context():
            global collector_modules
            from collectors import auto_register_collectors, COLLECTORS
            auto_register_collectors()
            collector_modules = COLLECTORS.copy()
            print(f"Collectors loaded: {list(collector_modules.keys())}")
    except Exception as e:
        print(f"Collector loading warning: {e}")

def init_compliance_frameworks():
    with app.app_context():
        try:
            db.create_all()
            print("Database tables created")
            
            if Framework.query.first():
                print("Database already contains data - skipping initialization")
                return
            
            soc2_framework = Framework(
                name="SOC2 Type II",
                description="Service Organization Control 2 Type II - Security, Availability, Processing Integrity, Confidentiality, Privacy"
            )
            db.session.add(soc2_framework)
            db.session.commit()
            
            soc2_controls = [
                Control(framework_id=soc2_framework.id, control_code="CC1.1", description="Control Environment", evidence_frequency_days=30),
                Control(framework_id=soc2_framework.id, control_code="CC2.1", description="Communication of Information", evidence_frequency_days=30),
                Control(framework_id=soc2_framework.id, control_code="CC3.1", description="Risk Assessment and Design", evidence_frequency_days=90),
                Control(framework_id=soc2_framework.id, control_code="CC4.1", description="System and Information Monitoring", evidence_frequency_days=7),
                Control(framework_id=soc2_framework.id, control_code="CC5.1", description="Control Activities", evidence_frequency_days=30),
                Control(framework_id=soc2_framework.id, control_code="CC6.1", description="Logical and Physical Access", evidence_frequency_days=30),
                Control(framework_id=soc2_framework.id, control_code="CC7.1", description="System Operations", evidence_frequency_days=30),
                Control(framework_id=soc2_framework.id, control_code="CC8.1", description="Data Management", evidence_frequency_days=30),
                Control(framework_id=soc2_framework.id, control_code="CC9.1", description="Information Security Program", evidence_frequency_days=90),
                Control(framework_id=soc2_framework.id, control_code="CC10.1", description="Risk Mitigation", evidence_frequency_days=90),
                
                Control(framework_id=soc2_framework.id, control_code="A1.1", description="Availability Monitoring", evidence_frequency_days=7),
                Control(framework_id=soc2_framework.id, control_code="A2.1", description="Incident Response", evidence_frequency_days=30),
                Control(framework_id=soc2_framework.id, control_code="A3.1", description="Disaster Recovery", evidence_frequency_days=90),
                Control(framework_id=soc2_framework.id, control_code="A4.1", description="Backup and Recovery", evidence_frequency_days=30),
                Control(framework_id=soc2_framework.id, control_code="A5.1", description="System Availability", evidence_frequency_days=7),
                
                Control(framework_id=soc2_framework.id, control_code="S1.1", description="Access Control Management", evidence_frequency_days=30),
                Control(framework_id=soc2_framework.id, control_code="S2.1", description="User Authentication", evidence_frequency_days=30),
                Control(framework_id=soc2_framework.id, control_code="S3.1", description="Authorization Systems", evidence_frequency_days=30),
                Control(framework_id=soc2_framework.id, control_code="S4.1", description="Security Monitoring", evidence_frequency_days=7),
                Control(framework_id=soc2_framework.id, control_code="S5.1", description="Incident Management", evidence_frequency_days=30),
                
                Control(framework_id=soc2_framework.id, control_code="C1.1", description="Confidentiality Controls", evidence_frequency_days=30),
                Control(framework_id=soc2_framework.id, control_code="C2.1", description="Data Classification", evidence_frequency_days=90),
                Control(framework_id=soc2_framework.id, control_code="C3.1", description="Encryption Management", evidence_frequency_days=30),
                Control(framework_id=soc2_framework.id, control_code="C4.1", description="Data Loss Prevention", evidence_frequency_days=30),
                Control(framework_id=soc2_framework.id, control_code="C5.1", description="Privacy Controls", evidence_frequency_days=90),
                
                Control(framework_id=soc2_framework.id, control_code="P1.1", description="Privacy Policy", evidence_frequency_days=90),
                Control(framework_id=soc2_framework.id, control_code="P2.1", description="Privacy Notice", evidence_frequency_days=90),
                Control(framework_id=soc2_framework.id, control_code="P3.1", description="Consent Management", evidence_frequency_days=30),
                Control(framework_id=soc2_framework.id, control_code="P4.1", description="Privacy Rights", evidence_frequency_days=30),
                Control(framework_id=soc2_framework.id, control_code="P5.1", description="Privacy Assessment", evidence_frequency_days=90)
            ]
            
            for control in soc2_controls:
                db.session.add(control)
            
            iso_framework = Framework(
                name="ISO 27001:2022",
                description="International Organization for Standardization 27001:2022 - Information Security Management"
            )
            db.session.add(iso_framework)
            db.session.commit()
            
            iso_controls = [
                Control(framework_id=iso_framework.id, control_code="A.5.1", description="Policies for Information Security", evidence_frequency_days=90),
                Control(framework_id=iso_framework.id, control_code="A.5.2", description="Information Security Roles and Responsibilities", evidence_frequency_days=30),
                Control(framework_id=iso_framework.id, control_code="A.5.3", description="Segregation of Duties", evidence_frequency_days=30),
                Control(framework_id=iso_framework.id, control_code="A.5.4", description="Management Responsibilities", evidence_frequency_days=30),
                Control(framework_id=iso_framework.id, control_code="A.5.5", description="Contact with Special Interest Groups", evidence_frequency_days=90),
                Control(framework_id=iso_framework.id, control_code="A.5.6", description="Contact with Authorities", evidence_frequency_days=90),
                Control(framework_id=iso_framework.id, control_code="A.5.7", description="Documentation", evidence_frequency_days=30),
                Control(framework_id=iso_framework.id, control_code="A.5.8", description="Integrated Management System", evidence_frequency_days=90),
                Control(framework_id=iso_framework.id, control_code="A.5.9", description="Inventory of Information and Other Associated Assets", evidence_frequency_days=30),
                Control(framework_id=iso_framework.id, control_code="A.5.10", description="Acceptable Use of Information and Other Associated Assets", evidence_frequency_days=30),
                Control(framework_id=iso_framework.id, control_code="A.5.11", description="Return of Assets", evidence_frequency_days=30),
                Control(framework_id=iso_framework.id, control_code="A.5.12", description="Classification of Information", evidence_frequency_days=30),
                Control(framework_id=iso_framework.id, control_code="A.5.13", description="Labelling of Information", evidence_frequency_days=30),
                Control(framework_id=iso_framework.id, control_code="A.5.14", description="Information Transfer", evidence_frequency_days=30),
                Control(framework_id=iso_framework.id, control_code="A.5.15", description="Access Control", evidence_frequency_days=30),
                Control(framework_id=iso_framework.id, control_code="A.5.16", description="Identity Management and Authentication", evidence_frequency_days=30),
                Control(framework_id=iso_framework.id, control_code="A.5.17", description="Authentication Information", evidence_frequency_days=30),
                Control(framework_id=iso_framework.id, control_code="A.5.18", description="Access Rights", evidence_frequency_days=30),
                Control(framework_id=iso_framework.id, control_code="A.5.19", description="Information Security in Supplier Relationships", evidence_frequency_days=90),
                Control(framework_id=iso_framework.id, control_code="A.5.20", description="Addressing Information Security within Supplier Agreements", evidence_frequency_days=30),
                Control(framework_id=iso_framework.id, control_code="A.5.21", description="Managing Information Security in the ICT Supply Chain", evidence_frequency_days=90),
                Control(framework_id=iso_framework.id, control_code="A.5.22", description="Monitoring Supplier Services", evidence_frequency_days=30),
                Control(framework_id=iso_framework.id, control_code="A.5.23", description="Managing Information Security in the Cloud", evidence_frequency_days=30),
                Control(framework_id=iso_framework.id, control_code="A.5.24", description="Use of Cloud Services", evidence_frequency_days=30),
                Control(framework_id=iso_framework.id, control_code="A.5.25", description="Protection of Information in the Cloud", evidence_frequency_days=30),
                Control(framework_id=iso_framework.id, control_code="A.5.26", description="Identity and Authentication in the Cloud", evidence_frequency_days=30),
                Control(framework_id=iso_framework.id, control_code="A.5.27", description="Physical Entry Monitoring", evidence_frequency_days=7),
                Control(framework_id=iso_framework.id, control_code="A.5.28", description="Physical Security Monitoring", evidence_frequency_days=7),
                Control(framework_id=iso_framework.id, control_code="A.5.29", description="Physical Security Threats", evidence_frequency_days=30),
                Control(framework_id=iso_framework.id, control_code="A.5.30", description="Physical Security Incidents", evidence_frequency_days=30),
                Control(framework_id=iso_framework.id, control_code="A.5.31", description="Secure Disposal", evidence_frequency_days=30),
                Control(framework_id=iso_framework.id, control_code="A.5.32", description="Physical Media Transfer", evidence_frequency_days=30),
                Control(framework_id=iso_framework.id, control_code="A.5.33", description="Network Segmentation", evidence_frequency_days=30),
                Control(framework_id=iso_framework.id, control_code="A.5.34", description="Network Filtering", evidence_frequency_days=30),
                Control(framework_id=iso_framework.id, control_code="A.5.35", description="Network Monitoring", evidence_frequency_days=7),
                Control(framework_id=iso_framework.id, control_code="A.5.36", description="Network Security", evidence_frequency_days=30),
                Control(framework_id=iso_framework.id, control_code="A.5.37", description="Malware Protection", evidence_frequency_days=7),
                Control(framework_id=iso_framework.id, control_code="A.5.38", description="Vulnerability Management", evidence_frequency_days=30),
                Control(framework_id=iso_framework.id, control_code="A.5.39", description="Penetration Testing", evidence_frequency_days=90),
                Control(framework_id=iso_framework.id, control_code="A.5.40", description="Security Audits", evidence_frequency_days=90),
                Control(framework_id=iso_framework.id, control_code="A.18.8", description="Compliance with policies, rules and standards", evidence_frequency_days=90)
            ]
            
            for control in iso_controls:
                db.session.add(control)
            
            projects = [
                Project(
                    name="SOC2 Type II Audit 2024",
                    description="Annual SOC2 Type II compliance audit for cloud services",
                    framework_id=soc2_framework.id
                ),
                Project(
                    name="ISO 27001 Certification",
                    description="ISO 27001:2022 certification preparation and maintenance",
                    framework_id=iso_framework.id
                ),
                Project(
                    name="Multi-Framework Compliance",
                    description="Combined SOC2 and ISO 27001 compliance program",
                    framework_id=soc2_framework.id
                ),
            ]
            
            for project in projects:
                db.session.add(project)
            
            db.session.commit()
            
            frameworks_count = Framework.query.count()
            controls_count = Control.query.count()
            projects_count = Project.query.count()
            
            print(f"Compliance frameworks initialized: {frameworks_count} frameworks, {controls_count} controls, {projects_count} projects")
            
        except Exception as e:
            print(f"Database initialization error: {e}")
            db.session.rollback()
            raise

def verify_system():
    with app.app_context():
        try:
            db.session.execute(text("SELECT 1"))
            
            frameworks_count = Framework.query.count()
            controls_count = Control.query.count()
            projects_count = Project.query.count()
            collectors_count = len(collector_modules)
            
            print(f"System initialization complete")
            print(f"Database: Connected")
            print(f"Frameworks: {frameworks_count}")
            print(f"Controls: {controls_count}")
            print(f"Projects: {projects_count}")
            print(f"Collectors: {collectors_count}")
            print(f"Directories: Ready")
            print(f"Compliance Evidence Collector is ready to use")
            
        except Exception as e:
            print(f"System verification failed: {e}")
            raise

def main():
    print("Initializing Compliance Evidence Collector")
    print("=" * 50)
    
    try:
        print("Creating directories...")
        create_directories()
        
        print("Setting up database...")
        setup_database_extensions()
        
        print("Loading collectors...")
        load_collectors()
        
        print("Initializing compliance frameworks...")
        init_compliance_frameworks()
        
        print("Verifying system...")
        verify_system()
        
    except Exception as e:
        print(f"Initialization failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
