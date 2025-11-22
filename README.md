# Hospital Management System (Streamlit)

A role-based, GDPR-aware Hospital Management System built with **Streamlit**, **SQLite**, and **Python**. It demonstrates implementation of the CIA Triad (Confidentiality, Integrity, Availability) via authentication, anonymization, audit logging, and controlled data exposure.

## Features
- **Role-Based Access Control**: `admin`, `doctor`, `receptionist` roles with distinct permissions.
- **Authentication**: Passwords securely stored using SHA-256 hashing.
- **Patient Data Management**: Add/view patient records; raw vs anonymized views depending on role.
- **Data Anonymization**: Admin can anonymize patient names, contacts, and diagnoses (partial masking) with reversible separation (original data retained, anonymized stored separately).
- **⭐ Reversible Encryption (Fernet)**: Admin can encrypt patient data with Fernet encryption and decrypt on-demand for authorized viewing.
- **Audit Logging**: Every sensitive action (login, failed login, view, anonymize, encrypt, export) recorded in `logs` table.
- **⭐ Real-Time Activity Graphs**: Visual analytics showing user activity trends, action breakdowns, user comparisons, and 7-day activity using Altair charts.
- **⭐ Data Retention Policy**: Configurable GDPR-compliant retention periods (30-3650 days) with auto-anonymize or auto-delete options for old records.
- **⭐ GDPR Consent Banner**: First-time users see a consent banner; acceptance is logged and required to access the system.
- **Export**: CSV export of patient data (raw/anonymized/encrypted) and audit logs.
- **System Metrics**: Dashboard showing counts (patients, users, logs, anonymized records, encrypted records).
- **Dark Theming**: Custom dark UI with gradient accents and improved readability.

## Tech Stack
- **Frontend**: Streamlit
- **Database**: SQLite (`hospital_management.db`)
- **Security**: SHA-256 password hashing, Fernet encryption, selective exposure, anonymization helpers
- **Visualization**: Altair for interactive activity graphs
- **Other**: `pandas` for tabular display/export, `cryptography` for Fernet encryption

## Directory Structure
```
app.py               # Main Streamlit application
database_setup.py    # Initializes database schema + seed data
requirements.txt     # Python dependencies
hospital_management.db (generated) # SQLite database file after setup
```

## Database Schema
### users
| Field       | Type    | Notes                              |
|-------------|---------|------------------------------------|
| user_id     | INTEGER | PK, autoincrement                  |
| username    | TEXT    | Unique                             |
| password    | TEXT    | SHA-256 hash                       |
| role        | TEXT    | One of: admin, doctor, receptionist|
| created_at  | TIMESTAMP | Default CURRENT_TIMESTAMP        |

### patients
| Field              | Type     | Notes                                  |
|--------------------| ---------|----------------------------------------|
| patient_id         | INTEGER  | PK, autoincrement                      |
| name               | TEXT     | Raw name                               |
| contact            | TEXT     | Raw contact                            |
| diagnosis          | TEXT     | Raw diagnosis                          |
| encrypted_name     | TEXT     | Fernet encrypted name                  |
| encrypted_contact  | TEXT     | Fernet encrypted contact               |
| encrypted_diagnosis| TEXT     | Fernet encrypted diagnosis             |
| anonymized_name    | TEXT     | Generated via patient_id               |
| anonymized_contact | TEXT     | Last 4 digits retained                 |
| anonymized_diagnosis | TEXT   | Partial masking                        |
| date_added         | TIMESTAMP| Default CURRENT_TIMESTAMP              |
| last_modified      | TIMESTAMP| Updated during anonymization           |
| is_anonymized      | INTEGER  | 0/1 flag                               |
| is_encrypted       | INTEGER  | 0/1 flag                               |
| is_anonymized      | INTEGER  | 0/1 flag                               |

### logs
| Field      | Type     | Notes                                 |
|------------|----------|---------------------------------------|
| log_id     | INTEGER  | PK, autoincrement                     |
| user_id    | INTEGER  | Nullable (failed login)               |
| username   | TEXT     | Copied for integrity (even if deleted)|
| role       | TEXT     | Role at time of action                |
| action     | TEXT     | Action code (LOGIN, VIEW_RAW_DATA, etc.)|
| timestamp  | TIMESTAMP| Default CURRENT_TIMESTAMP             |
| details    | TEXT     | Context                               |
| ip_address | TEXT     | Reserved (not populated currently)    |

### encryption_keys
| Field          | Type     | Notes                                 |
|----------------|----------|---------------------------------------|
| key_id         | INTEGER  | PK, autoincrement                     |
| encryption_key | TEXT     | Fernet encryption key (base64)        |
| created_at     | TIMESTAMP| Default CURRENT_TIMESTAMP             |
| is_active      | INTEGER  | 1 for active key                      |

### retention_settings
| Field          | Type     | Notes                                 |
|----------------|----------|---------------------------------------|
| setting_id     | INTEGER  | PK, autoincrement                     |
| retention_days | INTEGER  | Days before action (default 365)      |
| auto_anonymize | INTEGER  | 1 to auto-anonymize old records       |
| auto_delete    | INTEGER  | 1 to auto-delete old records          |
| last_updated   | TIMESTAMP| Last settings update                  |

### user_consent
| Field             | Type     | Notes                              |
|-------------------|----------|------------------------------------|  
| consent_id        | INTEGER  | PK, autoincrement                  |
| user_id           | INTEGER  | FK to users                        |
| consent_given     | INTEGER  | 0/1 flag                           |
| consent_timestamp | TIMESTAMP| When consent was given             |
| consent_text      | TEXT     | Full consent terms shown           |
| ip_address        | TEXT     | Reserved for IP tracking           |

## Roles & Permissions
| Role         | Actions Allowed |
|--------------|---------------------------------------------------------------------------------|
| Admin        | View raw/anonymized/encrypted data, encrypt/decrypt, anonymize, retention policy, activity graphs, export, logs, metrics |
| Doctor       | View anonymized patient data + statistics                                       |
| Receptionist | Add patient, view protected list (no sensitive fields)                          |

## Setup & Run (Recommended: Virtual Environment)
```powershell
# 1. Navigate
cd "c:\Users\Hp\OneDrive\Desktop\k224391\Sem_7\IS\Assignments\A4"

# 2. Create venv (Python 3.11+ recommended for compatibility)
python -m venv venv

# 3. Activate
./venv/Scripts/activate

# 4. Install dependencies
pip install -r requirements.txt

# 5. Initialize database (creates tables + seed users + sample patients)
python database_setup.py

# 6. Run app
streamlit run app.py
```

If using Python 3.13 and you encounter build issues with older `pandas` releases, ensure `pandas>=2.2.0` is installed.

## Default Credentials (For Testing)
- Admin: `admin` / `admin123`
- Doctor: `Dr. Bob` / `doc123`
- Receptionist: `Alice_recep` / `rec123`

## Data Anonymization Logic
- Name → `ANON_<ID>` (example: `ANON_0005`)
- Contact → `XXX-XXX-1234` (last 4 digits preserved)
- Diagnosis → First 3 chars + mask (e.g., `Hyp********`)

## ⭐ New Features

### 1. Reversible Encryption (Fernet)
- **Encrypt Patient Data**: Admin can encrypt all patient records using Fernet symmetric encryption
- **Decrypt On-Demand**: Admin can view decrypted data when needed for authorized purposes
- **Secure Key Storage**: Encryption keys stored in dedicated `encryption_keys` table
- **Dual Protection**: Data can be both encrypted (reversible) AND anonymized (one-way)

### 2. Real-Time Activity Graphs
- **Daily Activity Trend**: Line chart showing actions over time
- **Actions Breakdown**: Bar chart of action types distribution
- **User Activity Comparison**: Compare activity levels across users by role
- **7-Day Activity**: Stacked bar chart showing recent week's detailed breakdown
- **Dark-Themed Charts**: All visualizations styled to match UI theme

### 3. Data Retention Policy (GDPR)
- **Configurable Period**: Set retention from 30 to 3650 days
- **Auto-Anonymize**: Automatically anonymize records older than retention period
- **Auto-Delete**: Option to permanently delete old records instead
- **Manual Trigger**: Apply retention policy on-demand
- **Affected Records Check**: Preview how many records would be impacted
- **Audit Trail**: All retention actions logged

### 4. GDPR Consent Banner
- **First-Time Prompt**: Users see consent banner on first login after registration
- **Detailed Terms**: Clear explanation of data processing practices
- **Accept/Decline**: Users must accept to proceed with system access
- **Consent Logging**: All consent decisions recorded with timestamp
- **Consent Tracking**: System checks consent status before allowing access

## Security & Compliance Notes
- Passwords hashed at rest (SHA-256, no plaintext storage).
- **Fernet encryption** for reversible data protection with secure key management.
- Audit trail preserved even if users removed (username copied into log row).
- Role-based selective access prevents unauthorized exposure.
- Anonymization supports privacy for analytics while retaining operational identifiers.
- **GDPR compliance**: Consent management, data retention policies, encryption, logging, and pseudonymization.
- **Real-time monitoring**: Activity graphs provide visibility into system usage patterns.

## Exporting Data
Within Admin dashboard:
- Export raw or anonymized patient data (`CSV`)
- Export full audit logs (`CSV`)

## Resetting the Database
```powershell
python -c "import database_setup; database_setup.reset_database()"
```
(Regenerates tables + seed content.)

## Customization
- Modify theme: Update the CSS block near the top of `app.py`.
- Extend encryption: Integrate `Fernet` where needed (key generation prepared).
- Add roles: Adjust `users.role` constraint + permission logic in `app.py`.

## Future Enhancement Ideas
- Token-based sessions instead of simple state flag
- IP capture & geo logging
- Fine-grained row-level permissions
- Encryption at rest for sensitive fields
- Pagination & search for large datasets
- Automated backups & retention policies

## Troubleshooting
| Issue | Cause | Fix |
|-------|-------|-----|
| Pandas build fails | Python version too new | Use Python 3.11/3.12 or upgrade pandas |
| No anonymized data | Not yet processed | Use Admin tab "Anonymize All" |
| Export button no file | Empty dataset | Verify records exist before exporting |

## License
Educational / academic assignment context. Add explicit license if distributing.

---
**Last Updated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
