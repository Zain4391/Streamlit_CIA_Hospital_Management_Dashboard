"""
Hospital Management System - Database Setup
Implements secure database structure for GDPR-compliant patient management
"""

import sqlite3
from datetime import datetime
import hashlib
from cryptography.fernet import Fernet

def hash_password(password):
    """Hash password using SHA-256 for secure storage"""
    return hashlib.sha256(password.encode()).hexdigest()

def initialize_database():
    """
    Initialize SQLite database with all required tables
    Implements database schema for users, patients, and audit logs
    """
    conn = sqlite3.connect('hospital_management.db')
    cursor = conn.cursor()
    
    # Create users table with role-based access control
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT NOT NULL CHECK(role IN ('admin', 'doctor', 'receptionist')),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Create patients table with both raw and anonymized data + encrypted fields
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS patients (
            patient_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            contact TEXT NOT NULL,
            diagnosis TEXT NOT NULL,
            encrypted_name TEXT,
            encrypted_contact TEXT,
            encrypted_diagnosis TEXT,
            anonymized_name TEXT,
            anonymized_contact TEXT,
            anonymized_diagnosis TEXT,
            date_added TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            last_modified TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            is_anonymized INTEGER DEFAULT 0,
            is_encrypted INTEGER DEFAULT 0
        )
    ''')
    
    # Create encryption_keys table to store Fernet encryption key
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS encryption_keys (
            key_id INTEGER PRIMARY KEY AUTOINCREMENT,
            encryption_key TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            is_active INTEGER DEFAULT 1
        )
    ''')
    
    # Generate and store encryption key if not exists
    cursor.execute('SELECT COUNT(*) FROM encryption_keys WHERE is_active = 1')
    if cursor.fetchone()[0] == 0:
        key = Fernet.generate_key().decode('utf-8')
        cursor.execute('INSERT INTO encryption_keys (encryption_key) VALUES (?)', (key,))
    
    # Create retention_settings table for GDPR data retention
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS retention_settings (
            setting_id INTEGER PRIMARY KEY AUTOINCREMENT,
            retention_days INTEGER DEFAULT 365,
            auto_anonymize INTEGER DEFAULT 1,
            auto_delete INTEGER DEFAULT 0,
            last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Insert default retention settings if not exists
    cursor.execute('SELECT COUNT(*) FROM retention_settings')
    if cursor.fetchone()[0] == 0:
        cursor.execute('INSERT INTO retention_settings (retention_days, auto_anonymize) VALUES (365, 1)')
    
    # Create user_consent table for GDPR consent tracking
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS user_consent (
            consent_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            consent_given INTEGER DEFAULT 0,
            consent_timestamp TIMESTAMP,
            consent_text TEXT,
            ip_address TEXT,
            FOREIGN KEY (user_id) REFERENCES users(user_id)
        )
    ''')
    
    # Create logs table for audit trail (Integrity requirement)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS logs (
            log_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            username TEXT,
            role TEXT,
            action TEXT NOT NULL,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            details TEXT,
            ip_address TEXT,
            FOREIGN KEY (user_id) REFERENCES users(user_id)
        )
    ''')
    
    # Insert default users (passwords are hashed)
    default_users = [
        ('admin', 'admin123', 'admin'),
        ('Dr. Bob', 'doc123', 'doctor'),
        ('Alice_recep', 'rec123', 'receptionist')
    ]
    
    for username, password, role in default_users:
        cursor.execute('''
            INSERT OR IGNORE INTO users (username, password, role) 
            VALUES (?, ?, ?)
        ''', (username, hash_password(password), role))
    
    # Insert sample patient data for demonstration
    sample_patients = [
        ('John Smith', '555-123-4567', 'Hypertension'),
        ('Sarah Johnson', '555-234-5678', 'Type 2 Diabetes'),
        ('Michael Brown', '555-345-6789', 'Asthma'),
        ('Emily Davis', '555-456-7890', 'Migraine'),
        ('David Wilson', '555-567-8901', 'Arthritis')
    ]
    
    for name, contact, diagnosis in sample_patients:
        cursor.execute('''
            INSERT OR IGNORE INTO patients (name, contact, diagnosis) 
            VALUES (?, ?, ?)
        ''', (name, contact, diagnosis))
    
    conn.commit()
    conn.close()
    
    print("✓ Database initialized successfully!")
    print("✓ Default users created:")
    print("  - admin / admin123 (Admin)")
    print("  - Dr. Bob / doc123 (Doctor)")
    print("  - Alice_recep / rec123 (Receptionist)")
    print("✓ Sample patient data added")

def reset_database():
    """Reset database to initial state"""
    conn = sqlite3.connect('hospital_management.db')
    cursor = conn.cursor()
    
    cursor.execute('DROP TABLE IF EXISTS users')
    cursor.execute('DROP TABLE IF EXISTS patients')
    cursor.execute('DROP TABLE IF EXISTS logs')
    cursor.execute('DROP TABLE IF EXISTS encryption_keys')
    cursor.execute('DROP TABLE IF EXISTS retention_settings')
    cursor.execute('DROP TABLE IF EXISTS user_consent')
    
    conn.commit()
    conn.close()
    
    print("Database reset completed!")
    initialize_database()

if __name__ == "__main__":
    initialize_database()