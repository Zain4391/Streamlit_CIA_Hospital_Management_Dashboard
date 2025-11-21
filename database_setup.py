"""
Hospital Management System - Database Setup
Implements secure database structure for GDPR-compliant patient management
"""

import sqlite3
from datetime import datetime
import hashlib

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
    
    # Create patients table with both raw and anonymized data
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS patients (
            patient_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            contact TEXT NOT NULL,
            diagnosis TEXT NOT NULL,
            anonymized_name TEXT,
            anonymized_contact TEXT,
            anonymized_diagnosis TEXT,
            date_added TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            last_modified TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            is_anonymized INTEGER DEFAULT 0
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
    
    conn.commit()
    conn.close()
    
    print("Database reset completed!")
    initialize_database()

if __name__ == "__main__":
    initialize_database()