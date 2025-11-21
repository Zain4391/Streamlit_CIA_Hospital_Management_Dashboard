# Hospital Management System (Streamlit)

A role-based, GDPR-aware Hospital Management System built with **Streamlit**, **SQLite**, and **Python**. It demonstrates implementation of the CIA Triad (Confidentiality, Integrity, Availability) via authentication, anonymization, audit logging, and controlled data exposure.

## Features
- **Role-Based Access Control**: `admin`, `doctor`, `receptionist` roles with distinct permissions.
- **Authentication**: Passwords securely stored using SHA-256 hashing.
- **Patient Data Management**: Add/view patient records; raw vs anonymized views depending on role.
- **Data Anonymization**: Admin can anonymize patient names, contacts, and diagnoses (partial masking) with reversible separation (original data retained, anonymized stored separately).
- **Audit Logging**: Every sensitive action (login, failed login, view, anonymize, export) recorded in `logs` table.
- **Export**: CSV export of patient data (raw/anonymized) and audit logs.
- **System Metrics**: Dashboard showing counts (patients, users, logs, anonymized records).
- **Dark Theming**: Custom dark UI with gradient accents and improved readability.

## Tech Stack
- **Frontend**: Streamlit
- **Database**: SQLite (`hospital_management.db`)
- **Security**: SHA-256 password hashing, selective exposure, anonymization helpers
- **Other**: `pandas` for tabular display/export, `cryptography` (key generation placeholder for future encryption use)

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
|--------------------|----------|----------------------------------------|
| patient_id         | INTEGER  | PK, autoincrement                      |
| name               | TEXT     | Raw name                               |
| contact            | TEXT     | Raw contact                            |
| diagnosis          | TEXT     | Raw diagnosis                          |
| anonymized_name    | TEXT     | Generated via patient_id               |
| anonymized_contact | TEXT     | Last 4 digits retained                 |
| anonymized_diagnosis | TEXT   | Partial masking                        |
| date_added         | TIMESTAMP| Default CURRENT_TIMESTAMP              |
| last_modified      | TIMESTAMP| Updated during anonymization           |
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

## Roles & Permissions
| Role         | Actions Allowed |
|--------------|-----------------|
| Admin        | View raw + anonymized data, anonymize, export, logs, metrics |
| Doctor       | View anonymized patient data + statistics                    |
| Receptionist | Add patient, view protected list (no sensitive fields)       |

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

## Security & Compliance Notes
- Passwords hashed at rest (no plaintext storage).
- Audit trail preserved even if users removed (username copied into log row).
- Role-based selective access prevents unauthorized exposure.
- Anonymization supports privacy for analytics while retaining operational identifiers.
- GDPR alignment via minimization, controlled access, logging, and pseudonymization.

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
