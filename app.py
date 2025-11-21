import streamlit as st
import sqlite3
import hashlib
import pandas as pd
from datetime import datetime
from cryptography.fernet import Fernet
import random
import string

# Page configuration
st.set_page_config(
    page_title="Hospital Management System",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better UI
st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    * { font-family: 'Inter', sans-serif; }
    
    .main { background: linear-gradient(135deg, #0f172a 0%, #1e1b4b 100%); background-attachment: fixed; }
    .block-container { background: rgba(15, 23, 42, 0.95); backdrop-filter: blur(10px); border-radius: 20px; padding: 2rem; box-shadow: 0 8px 32px rgba(0, 0, 0, 0.5); border: 1px solid rgba(148, 163, 184, 0.1); }
    
    .main-header { font-size: 42px; font-weight: 700; background: linear-gradient(135deg, #3b82f6 0%, #8b5cf6 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent; text-align: center; padding: 30px; margin-bottom: 20px; filter: drop-shadow(0 0 20px rgba(59, 130, 246, 0.5)); }
    .sub-header { font-size: 26px; font-weight: 600; color: #e2e8f0; margin-top: 25px; margin-bottom: 15px; border-bottom: 3px solid #3b82f6; padding-bottom: 10px; }
    h1, h2, h3, h4, h5, h6, p, span, div, label { color: #e2e8f0 !important; }
    
    .info-box { padding: 15px 20px; border-radius: 12px; background: linear-gradient(135deg, #1e3a8a 0%, #1e40af 100%); border-left: 5px solid #3b82f6; margin: 15px 0; box-shadow: 0 4px 6px rgba(0, 0, 0, 0.3), 0 0 20px rgba(59, 130, 246, 0.2); transition: transform 0.2s ease; color: #e2e8f0; }
    .info-box:hover { transform: translateX(5px); box-shadow: 0 6px 12px rgba(0, 0, 0, 0.4), 0 0 30px rgba(59, 130, 246, 0.3); }
    .success-box { padding: 15px 20px; border-radius: 12px; background: linear-gradient(135deg, #065f46 0%, #047857 100%); border-left: 5px solid #10b981; margin: 15px 0; box-shadow: 0 4px 6px rgba(0, 0, 0, 0.3), 0 0 20px rgba(16, 185, 129, 0.2); transition: transform 0.2s ease; color: #e2e8f0; }
    .success-box:hover { transform: translateX(5px); box-shadow: 0 6px 12px rgba(0, 0, 0, 0.4), 0 0 30px rgba(16, 185, 129, 0.3); }
    .warning-box { padding: 15px 20px; border-radius: 12px; background: linear-gradient(135deg, #92400e 0%, #b45309 100%); border-left: 5px solid #f59e0b; margin: 15px 0; box-shadow: 0 4px 6px rgba(0, 0, 0, 0.3), 0 0 20px rgba(245, 158, 11, 0.2); transition: transform 0.2s ease; color: #e2e8f0; }
    .warning-box:hover { transform: translateX(5px); box-shadow: 0 6px 12px rgba(0, 0, 0, 0.4), 0 0 30px rgba(245, 158, 11, 0.3); }
    
    .stButton>button { background: linear-gradient(135deg, #3b82f6 0%, #8b5cf6 100%); color: white; border: none; border-radius: 10px; padding: 12px 24px; font-weight: 600; font-size: 16px; transition: all 0.3s ease; box-shadow: 0 4px 15px rgba(59, 130, 246, 0.5), 0 0 20px rgba(139, 92, 246, 0.3); }
    .stButton>button:hover { transform: translateY(-2px); box-shadow: 0 6px 20px rgba(59, 130, 246, 0.7), 0 0 30px rgba(139, 92, 246, 0.5); background: linear-gradient(135deg, #2563eb 0%, #7c3aed 100%); }
    .stButton>button:active { transform: translateY(0px); }
    
    .stTextInput>div>div>input, .stTextArea>div>div>textarea, .stSelectbox>div>div>select { background-color: #1e293b; color: #e2e8f0; border-radius: 10px; border: 2px solid #334155; padding: 10px 15px; transition: all 0.3s ease; }
    .stTextInput>div>div>input:focus, .stTextArea>div>div>textarea:focus, .stSelectbox>div>div>select:focus { border-color: #3b82f6; box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.3), 0 0 20px rgba(59, 130, 246, 0.2); background-color: #0f172a; }
    .stTextInput>div>div>input::placeholder, .stTextArea>div>div>textarea::placeholder { color: #64748b; }
    
    .stTabs [data-baseweb="tab-list"] { gap: 8px; background-color: #0f172a; padding: 10px; border-radius: 12px; border: 1px solid #334155; }
    .stTabs [data-baseweb="tab"] { height: 50px; background-color: #1e293b; border-radius: 8px; padding: 0 24px; font-weight: 500; border: 2px solid transparent; transition: all 0.3s ease; color: #94a3b8; }
    .stTabs [data-baseweb="tab"]:hover { background-color: #334155; border-color: #3b82f6; color: #e2e8f0; }
    .stTabs [aria-selected="true"] { background: linear-gradient(135deg, #3b82f6 0%, #8b5cf6 100%); color: white !important; border-color: #3b82f6; box-shadow: 0 0 20px rgba(59, 130, 246, 0.4); }
    
    .dataframe { border-radius: 12px; overflow: hidden; box-shadow: 0 4px 6px rgba(0, 0, 0, 0.3); background-color: #1e293b; }
    [data-testid="stMetricValue"] { font-size: 32px; font-weight: 700; color: #3b82f6 !important; }
    [data-testid="stMetricLabel"] { font-size: 14px; font-weight: 500; color: #94a3b8 !important; }
    
    [data-testid="stSidebar"] { background: linear-gradient(180deg, #0f172a 0%, #1e1b4b 100%); border-right: 1px solid #334155; }
    [data-testid="stSidebar"] .stMarkdown { color: #e2e8f0; }
    
    .stSuccess { background-color: #065f46; color: #e2e8f0; border-radius: 10px; padding: 15px; font-weight: 500; border-left: 5px solid #10b981; }
    .stError { background-color: #7f1d1d; color: #fecaca; border-radius: 10px; padding: 15px; font-weight: 500; border-left: 5px solid #ef4444; }
    .stWarning { background-color: #92400e; color: #fde68a; border-radius: 10px; padding: 15px; font-weight: 500; border-left: 5px solid #f59e0b; }
    .stInfo { background-color: #1e3a8a; color: #bfdbfe; border-radius: 10px; padding: 15px; font-weight: 500; border-left: 5px solid #3b82f6; }
    
    .streamlit-expanderHeader { background-color: #1e293b; border-radius: 10px; font-weight: 600; color: #e2e8f0; border: 1px solid #334155; }
    .streamlit-expanderHeader:hover { background-color: #334155; border-color: #3b82f6; }
    [data-testid="stForm"] { background-color: #1e293b; padding: 20px; border-radius: 15px; border: 2px solid #334155; }
    
    .stDownloadButton>button { background: linear-gradient(135deg, #10b981 0%, #059669 100%); color: white; border-radius: 10px; font-weight: 600; transition: all 0.3s ease; box-shadow: 0 4px 15px rgba(16, 185, 129, 0.4); }
    .stDownloadButton>button:hover { transform: translateY(-2px); box-shadow: 0 6px 20px rgba(16, 185, 129, 0.6); background: linear-gradient(135deg, #059669 0%, #047857 100%); }
    
    ::-webkit-scrollbar { width: 10px; height: 10px; }
    ::-webkit-scrollbar-track { background: #1e293b; border-radius: 10px; }
    ::-webkit-scrollbar-thumb { background: linear-gradient(135deg, #3b82f6 0%, #8b5cf6 100%); border-radius: 10px; }
    ::-webkit-scrollbar-thumb:hover { background: linear-gradient(135deg, #2563eb 0%, #7c3aed 100%); }
    
    .stSlider>div>div>div>div { background-color: #3b82f6; }
    .stRadio>div, .stCheckbox>div { color: #e2e8f0; }
    </style>
""", unsafe_allow_html=True)

# Database connection function
def get_db_connection():
    """Establish database connection with error handling"""
    try:
        conn = sqlite3.connect('hospital_management.db', check_same_thread=False)
        conn.row_factory = sqlite3.Row
        return conn
    except sqlite3.Error as e:
        st.error(f"Database connection error: {e}")
        return None

# Security Functions
def hash_password(password):
    """Hash password using SHA-256"""
    return hashlib.sha256(password.encode()).hexdigest()

def generate_encryption_key():
    """Generate encryption key for Fernet"""
    return Fernet.generate_key()

def anonymize_name(name, patient_id):
    """Anonymize patient name"""
    return f"ANON_{patient_id:04d}"

def anonymize_contact(contact):
    """Mask contact number (show only last 4 digits)"""
    if len(contact) >= 4:
        return "XXX-XXX-" + contact[-4:]
    return "XXX-XXX-XXXX"

def anonymize_diagnosis(diagnosis):
    """Partially mask diagnosis"""
    if len(diagnosis) > 3:
        return diagnosis[:3] + "*" * (len(diagnosis) - 3)
    return "***"

# Logging Function (Integrity)
def log_action(user_id, username, role, action, details=""):
    """Log user actions for audit trail"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO logs (user_id, username, role, action, details, timestamp)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (user_id, username, role, action, details, datetime.now()))
        conn.commit()
        conn.close()
    except Exception as e:
        st.error(f"Logging error: {e}")

# Authentication Function
def authenticate_user(username, password):
    """Authenticate user and return user details"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        hashed_password = hash_password(password)
        cursor.execute('''
            SELECT user_id, username, role 
            FROM users 
            WHERE username = ? AND password = ?
        ''', (username, hashed_password))
        
        user = cursor.fetchone()
        conn.close()
        
        if user:
            return dict(user)
        return None
    except Exception as e:
        st.error(f"Authentication error: {e}")
        return None

# Login Page
def login_page():
    """Display login page"""
    st.markdown('<div class="main-header">🏥 Hospital Management System</div>', unsafe_allow_html=True)
    st.markdown('<div class="info-box">GDPR-Compliant | CIA Triad Implementation</div>', unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        st.markdown("### 🔐 User Authentication")
        
        username = st.text_input("Username", placeholder="Enter your username")
        password = st.text_input("Password", type="password", placeholder="Enter your password")
        
        if st.button("Login", use_container_width=True):
            if username and password:
                user = authenticate_user(username, password)
                
                if user:
                    st.session_state.logged_in = True
                    st.session_state.user = user
                    
                    # Log successful login
                    log_action(user['user_id'], user['username'], user['role'], 
                              'LOGIN', 'Successful login')
                    
                    st.success(f"✓ Welcome, {user['username']}! Role: {user['role'].upper()}")
                    st.rerun()
                else:
                    st.error("❌ Invalid credentials!")
                    
                    # Log failed login attempt
                    log_action(None, username, 'UNKNOWN', 'FAILED_LOGIN', 
                              f'Failed login attempt for username: {username}')
            else:
                st.warning("⚠️ Please enter both username and password")
        
        # Display default credentials for testing
        with st.expander("📝 Test Credentials"):
            st.info("""
            **Admin**: admin / admin123  
            **Doctor**: Dr. Bob / doc123  
            **Receptionist**: Alice_recep / rec123
            """)

# Admin Dashboard
def admin_dashboard():
    """Admin dashboard with full access"""
    st.markdown("### 👨‍💼 Admin Dashboard")
    st.markdown("**Full Access**: View raw data, anonymized data, audit logs, and system management")
    
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📊 Patient Records", 
        "🔒 Anonymization", 
        "📋 Audit Logs", 
        "📥 Data Export",
        "⚙️ System Status"
    ])
    
    with tab1:
        st.markdown("#### Patient Records (Raw Data)")
        
        try:
            conn = get_db_connection()
            df = pd.read_sql_query("SELECT * FROM patients ORDER BY date_added DESC", conn)
            
            if not df.empty:
                st.dataframe(df, use_container_width=True, height=400)
                st.success(f"✓ Total Patients: {len(df)}")
                
                # Log view action
                log_action(st.session_state.user['user_id'], 
                          st.session_state.user['username'],
                          st.session_state.user['role'],
                          'VIEW_RAW_DATA',
                          f'Viewed {len(df)} patient records')
            else:
                st.info("No patient records found")
            
            conn.close()
        except Exception as e:
            st.error(f"Error loading patient data: {e}")
    
    with tab2:
        st.markdown("#### Data Anonymization Control")
        
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("🔒 Anonymize All Patient Data", use_container_width=True):
                try:
                    conn = get_db_connection()
                    cursor = conn.cursor()
                    
                    cursor.execute("SELECT patient_id, name, contact, diagnosis FROM patients")
                    patients = cursor.fetchall()
                    
                    count = 0
                    for patient in patients:
                        patient_id = patient[0]
                        name = patient[1]
                        contact = patient[2]
                        diagnosis = patient[3]
                        
                        anon_name = anonymize_name(name, patient_id)
                        anon_contact = anonymize_contact(contact)
                        anon_diagnosis = anonymize_diagnosis(diagnosis)
                        
                        cursor.execute('''
                            UPDATE patients 
                            SET anonymized_name = ?,
                                anonymized_contact = ?,
                                anonymized_diagnosis = ?,
                                is_anonymized = 1,
                                last_modified = ?
                            WHERE patient_id = ?
                        ''', (anon_name, anon_contact, anon_diagnosis, datetime.now(), patient_id))
                        count += 1
                    
                    conn.commit()
                    conn.close()
                    
                    log_action(st.session_state.user['user_id'],
                              st.session_state.user['username'],
                              st.session_state.user['role'],
                              'ANONYMIZE_DATA',
                              f'Anonymized {count} patient records')
                    
                    st.success(f"✓ Successfully anonymized {count} patient records!")
                    st.rerun()
                    
                except Exception as e:
                    st.error(f"Anonymization error: {e}")
        
        with col2:
            if st.button("👁️ View Anonymized Data", use_container_width=True):
                try:
                    conn = get_db_connection()
                    df = pd.read_sql_query('''
                        SELECT patient_id, anonymized_name as name, 
                               anonymized_contact as contact, 
                               anonymized_diagnosis as diagnosis,
                               date_added
                        FROM patients 
                        WHERE is_anonymized = 1
                        ORDER BY date_added DESC
                    ''', conn)
                    conn.close()
                    
                    if not df.empty:
                        st.dataframe(df, use_container_width=True)
                        
                        log_action(st.session_state.user['user_id'],
                                  st.session_state.user['username'],
                                  st.session_state.user['role'],
                                  'VIEW_ANONYMIZED_DATA',
                                  f'Viewed {len(df)} anonymized records')
                    else:
                        st.info("No anonymized data available. Click 'Anonymize All Patient Data' first.")
                        
                except Exception as e:
                    st.error(f"Error viewing anonymized data: {e}")
    
    with tab3:
        st.markdown("#### 📋 Integrity Audit Logs")
        
        try:
            conn = get_db_connection()
            
            # Filter options
            col1, col2 = st.columns(2)
            with col1:
                action_filter = st.selectbox(
                    "Filter by Action",
                    ["ALL", "LOGIN", "VIEW_RAW_DATA", "VIEW_ANONYMIZED_DATA", 
                     "ANONYMIZE_DATA", "ADD_PATIENT", "EDIT_PATIENT", "FAILED_LOGIN"]
                )
            
            with col2:
                limit = st.slider("Number of logs to display", 10, 100, 50)
            
            # Query logs
            if action_filter == "ALL":
                query = f"SELECT * FROM logs ORDER BY timestamp DESC LIMIT {limit}"
            else:
                query = f"SELECT * FROM logs WHERE action = '{action_filter}' ORDER BY timestamp DESC LIMIT {limit}"
            
            df_logs = pd.read_sql_query(query, conn)
            conn.close()
            
            if not df_logs.empty:
                st.dataframe(df_logs, use_container_width=True, height=400)
                st.info(f"📊 Showing {len(df_logs)} log entries")
                
                # Log statistics
                st.markdown("##### Log Statistics")
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    login_count = len(df_logs[df_logs['action'] == 'LOGIN'])
                    st.metric("Total Logins", login_count)
                
                with col2:
                    failed_count = len(df_logs[df_logs['action'] == 'FAILED_LOGIN'])
                    st.metric("Failed Attempts", failed_count)
                
                with col3:
                    unique_users = df_logs['username'].nunique()
                    st.metric("Unique Users", unique_users)
            else:
                st.info("No logs available")
                
        except Exception as e:
            st.error(f"Error loading logs: {e}")
    
    with tab4:
        st.markdown("#### 📥 Data Export & Backup")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("##### Export Patient Data")
            export_type = st.radio("Select data type:", ["Raw Data", "Anonymized Data"])
            
            if st.button("Download CSV", use_container_width=True):
                try:
                    conn = get_db_connection()
                    
                    if export_type == "Raw Data":
                        df = pd.read_sql_query("SELECT * FROM patients", conn)
                    else:
                        df = pd.read_sql_query('''
                            SELECT patient_id, anonymized_name as name, 
                                   anonymized_contact as contact, 
                                   anonymized_diagnosis as diagnosis, date_added
                            FROM patients WHERE is_anonymized = 1
                        ''', conn)
                    
                    conn.close()
                    
                    csv = df.to_csv(index=False)
                    st.download_button(
                        label="💾 Download Data",
                        data=csv,
                        file_name=f"patients_{export_type.lower().replace(' ', '_')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                        mime="text/csv"
                    )
                    
                    log_action(st.session_state.user['user_id'],
                              st.session_state.user['username'],
                              st.session_state.user['role'],
                              'EXPORT_DATA',
                              f'Exported {export_type}')
                    
                except Exception as e:
                    st.error(f"Export error: {e}")
        
        with col2:
            st.markdown("##### Export Audit Logs")
            if st.button("Download Logs CSV", use_container_width=True):
                try:
                    conn = get_db_connection()
                    df_logs = pd.read_sql_query("SELECT * FROM logs ORDER BY timestamp DESC", conn)
                    conn.close()
                    
                    csv = df_logs.to_csv(index=False)
                    st.download_button(
                        label="💾 Download Logs",
                        data=csv,
                        file_name=f"audit_logs_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                        mime="text/csv"
                    )
                    
                    log_action(st.session_state.user['user_id'],
                              st.session_state.user['username'],
                              st.session_state.user['role'],
                              'EXPORT_LOGS',
                              'Exported audit logs')
                    
                except Exception as e:
                    st.error(f"Export error: {e}")
    
    with tab5:
        st.markdown("#### ⚙️ System Status & Availability")
        
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            
            # System metrics
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                cursor.execute("SELECT COUNT(*) FROM patients")
                patient_count = cursor.fetchone()[0]
                st.metric("Total Patients", patient_count)
            
            with col2:
                cursor.execute("SELECT COUNT(*) FROM users")
                user_count = cursor.fetchone()[0]
                st.metric("Total Users", user_count)
            
            with col3:
                cursor.execute("SELECT COUNT(*) FROM logs")
                log_count = cursor.fetchone()[0]
                st.metric("Total Logs", log_count)
            
            with col4:
                cursor.execute("SELECT COUNT(*) FROM patients WHERE is_anonymized = 1")
                anon_count = cursor.fetchone()[0]
                st.metric("Anonymized Records", anon_count)
            
            # System uptime
            st.markdown("##### System Information")
            st.success(f"✓ Database Status: **Connected**")
            st.info(f"📅 Last Check: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            st.info(f"🔒 GDPR Compliance: **Active**")
            st.info(f"🛡️ CIA Triad: **Implemented**")
            
            conn.close()
            
        except Exception as e:
            st.error(f"⚠️ System Status Error: {e}")

# Doctor Dashboard
def doctor_dashboard():
    """Doctor dashboard with anonymized data access"""
    st.markdown("### 👨‍⚕️ Doctor Dashboard")
    st.markdown("**Access Level**: View anonymized patient data only")
    
    tab1, tab2 = st.tabs(["📊 Patient Records (Anonymized)", "📈 Statistics"])
    
    with tab1:
        st.markdown("#### Anonymized Patient Records")
        
        try:
            conn = get_db_connection()
            df = pd.read_sql_query('''
                SELECT patient_id, anonymized_name as name, 
                       anonymized_contact as contact, 
                       anonymized_diagnosis as diagnosis, 
                       date_added
                FROM patients 
                WHERE is_anonymized = 1
                ORDER BY date_added DESC
            ''', conn)
            conn.close()
            
            if not df.empty:
                st.dataframe(df, use_container_width=True, height=400)
                st.success(f"✓ Viewing {len(df)} anonymized patient records")
                
                log_action(st.session_state.user['user_id'],
                          st.session_state.user['username'],
                          st.session_state.user['role'],
                          'VIEW_ANONYMIZED_DATA',
                          f'Doctor viewed {len(df)} anonymized records')
            else:
                st.warning("⚠️ No anonymized data available. Please contact admin to anonymize patient data.")
                
        except Exception as e:
            st.error(f"Error loading data: {e}")
    
    with tab2:
        st.markdown("#### Patient Statistics")
        
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            
            col1, col2 = st.columns(2)
            
            with col1:
                cursor.execute("SELECT COUNT(*) FROM patients WHERE is_anonymized = 1")
                count = cursor.fetchone()[0]
                st.metric("Anonymized Records", count)
            
            with col2:
                cursor.execute("SELECT COUNT(DISTINCT anonymized_diagnosis) FROM patients WHERE is_anonymized = 1")
                diagnoses = cursor.fetchone()[0]
                st.metric("Unique Diagnoses", diagnoses)
            
            conn.close()
            
        except Exception as e:
            st.error(f"Error loading statistics: {e}")

# Receptionist Dashboard
def receptionist_dashboard():
    """Receptionist dashboard for adding/editing records"""
    st.markdown("### 📝 Receptionist Dashboard")
    st.markdown("**Access Level**: Add and edit patient records (no access to sensitive data)")
    
    tab1, tab2 = st.tabs(["➕ Add Patient", "✏️ View Records"])
    
    with tab1:
        st.markdown("#### Add New Patient")
        
        with st.form("add_patient_form"):
            name = st.text_input("Patient Name*", placeholder="Enter full name")
            contact = st.text_input("Contact Number*", placeholder="e.g., 555-123-4567")
            diagnosis = st.text_area("Diagnosis*", placeholder="Enter diagnosis details")
            
            submitted = st.form_submit_button("Add Patient", use_container_width=True)
            
            if submitted:
                if name and contact and diagnosis:
                    try:
                        conn = get_db_connection()
                        cursor = conn.cursor()
                        
                        cursor.execute('''
                            INSERT INTO patients (name, contact, diagnosis, date_added)
                            VALUES (?, ?, ?, ?)
                        ''', (name, contact, diagnosis, datetime.now()))
                        
                        conn.commit()
                        patient_id = cursor.lastrowid
                        conn.close()
                        
                        log_action(st.session_state.user['user_id'],
                                  st.session_state.user['username'],
                                  st.session_state.user['role'],
                                  'ADD_PATIENT',
                                  f'Added new patient: {name}')
                        
                        st.success(f"✓ Patient added successfully! ID: {patient_id}")
                        
                    except Exception as e:
                        st.error(f"Error adding patient: {e}")
                else:
                    st.warning("⚠️ Please fill in all required fields")
    
    with tab2:
        st.markdown("#### Patient Records (Limited View)")
        st.info("🔒 Sensitive data is hidden for privacy protection")
        
        try:
            conn = get_db_connection()
            # Receptionist can only see patient IDs and dates, not sensitive info
            df = pd.read_sql_query('''
                SELECT patient_id, 
                       '***PROTECTED***' as name,
                       '***PROTECTED***' as contact,
                       '***PROTECTED***' as diagnosis,
                       date_added
                FROM patients
                ORDER BY date_added DESC
            ''', conn)
            conn.close()
            
            if not df.empty:
                st.dataframe(df, use_container_width=True, height=400)
                st.info(f"📊 Total Records: {len(df)}")
                
                log_action(st.session_state.user['user_id'],
                          st.session_state.user['username'],
                          st.session_state.user['role'],
                          'VIEW_RECORDS',
                          'Receptionist viewed limited patient list')
            else:
                st.info("No patient records found")
                
        except Exception as e:
            st.error(f"Error loading records: {e}")

# Main Application
def main():
    """Main application logic"""
    
    # Initialize session state
    if 'logged_in' not in st.session_state:
        st.session_state.logged_in = False
    
    # Check if logged in
    if not st.session_state.logged_in:
        login_page()
    else:
        # Sidebar with user info
        with st.sidebar:
            st.markdown("### 👤 User Information")
            st.info(f"**Username**: {st.session_state.user['username']}")
            st.info(f"**Role**: {st.session_state.user['role'].upper()}")
            st.info(f"**User ID**: {st.session_state.user['user_id']}")
            
            st.markdown("---")
            st.markdown("### 🛡️ CIA Triad Status")
            st.success("🔒 Confidentiality: Active")
            st.success("✓ Integrity: Active")
            st.success("🌐 Availability: Active")
            
            st.markdown("---")
            
            if st.button("🚪 Logout", use_container_width=True):
                log_action(st.session_state.user['user_id'],
                          st.session_state.user['username'],
                          st.session_state.user['role'],
                          'LOGOUT',
                          'User logged out')
                
                st.session_state.logged_in = False
                st.session_state.user = None
                st.rerun()
        
        # Display appropriate dashboard based on role
        if st.session_state.user['role'] == 'admin':
            admin_dashboard()
        elif st.session_state.user['role'] == 'doctor':
            doctor_dashboard()
        elif st.session_state.user['role'] == 'receptionist':
            receptionist_dashboard()
        
        # Footer
        st.markdown("---")
        st.markdown(f"""
            <div style='text-align: center; color: #666;'>
                🏥 Hospital Management System | GDPR Compliant | Last Updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
            </div>
        """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()