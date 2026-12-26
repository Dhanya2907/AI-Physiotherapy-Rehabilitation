import sqlite3
from datetime import datetime


# ============================================================
# DATABASE CONFIGURATION
# ============================================================

DATABASE_FILE = "physiotherapy.db"


# ============================================================
# DATABASE CONNECTION
# ============================================================

def get_connection():
    """Create and return a database connection."""
    connection = sqlite3.connect(DATABASE_FILE)

    # Allows rows to be accessed like dictionaries
    connection.row_factory = sqlite3.Row

    return connection


# ============================================================
# INITIALIZE DATABASE
# ============================================================

def initialize_database():
    """Create all required database tables."""

    connection = get_connection()
    cursor = connection.cursor()

    # --------------------------------------------------------
    # PATIENTS TABLE
    # --------------------------------------------------------

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS patients (
            patient_id TEXT PRIMARY KEY,
            patient_name TEXT NOT NULL,
            age INTEGER,
            gender TEXT,
            phone TEXT,
            created_date TEXT NOT NULL
        )
    """)

    # --------------------------------------------------------
    # EXERCISE SESSIONS TABLE
    # --------------------------------------------------------

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS exercise_sessions (
            session_id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id TEXT NOT NULL,
            exercise TEXT NOT NULL,
            session_date TEXT NOT NULL,
            duration_seconds REAL DEFAULT 0,
            total_repetitions INTEGER DEFAULT 0,
            correct_repetitions INTEGER DEFAULT 0,
            incorrect_repetitions INTEGER DEFAULT 0,
            performance_score REAL DEFAULT 0,
            
            FOREIGN KEY (patient_id)
            REFERENCES patients(patient_id)
        )
    """)

    # --------------------------------------------------------
    # EXERCISE RESULTS TABLE
    # --------------------------------------------------------

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS exercise_results (
            result_id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id INTEGER NOT NULL,
            prediction TEXT NOT NULL,
            confidence REAL DEFAULT 0,
            feedback TEXT,
            joint_angle REAL,
            timestamp TEXT NOT NULL,

            FOREIGN KEY (session_id)
            REFERENCES exercise_sessions(session_id)
        )
    """)

    connection.commit()
    connection.close()

    print("Database initialized successfully.")


# ============================================================
# PATIENT FUNCTIONS
# ============================================================

def add_patient(
    patient_id,
    patient_name,
    age,
    gender,
    phone
):
    """Add a new patient."""

    connection = get_connection()
    cursor = connection.cursor()

    try:

        cursor.execute("""
            INSERT INTO patients (
                patient_id,
                patient_name,
                age,
                gender,
                phone,
                created_date
            )
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            patient_id,
            patient_name,
            age,
            gender,
            phone,
            datetime.now().strftime(
                "%Y-%m-%d %H:%M:%S"
            )
        ))

        connection.commit()

        print(
            "Patient added successfully:",
            patient_id
        )

        return True

    except sqlite3.IntegrityError:

        print(
            "Error: Patient ID already exists."
        )

        return False

    except Exception as error:

        print(
            "Error adding patient:",
            error
        )

        return False

    finally:

        connection.close()


# ============================================================
# GET SINGLE PATIENT
# ============================================================

def get_patient(patient_id):
    """Return one patient by patient ID."""

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT *
        FROM patients
        WHERE patient_id = ?
    """, (patient_id,))

    patient = cursor.fetchone()

    connection.close()

    if patient:
        return dict(patient)

    return None


# ============================================================
# GET ALL PATIENTS
# ============================================================

def get_all_patients():
    """Return all registered patients."""

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT *
        FROM patients
        ORDER BY created_date DESC
    """)

    patients = cursor.fetchall()

    connection.close()

    return [
        dict(patient)
        for patient in patients
    ]


# ============================================================
# UPDATE PATIENT
# ============================================================

def update_patient(
    patient_id,
    patient_name,
    age,
    gender,
    phone
):
    """Update patient information."""

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        UPDATE patients
        SET
            patient_name = ?,
            age = ?,
            gender = ?,
            phone = ?
        WHERE patient_id = ?
    """, (
        patient_name,
        age,
        gender,
        phone,
        patient_id
    ))

    connection.commit()

    updated = cursor.rowcount > 0

    connection.close()

    return updated


# ============================================================
# DELETE PATIENT
# ============================================================

def delete_patient(patient_id):
    """Delete a patient."""

    connection = get_connection()
    cursor = connection.cursor()

    try:

        cursor.execute("""
            DELETE FROM patients
            WHERE patient_id = ?
        """, (patient_id,))

        connection.commit()

        deleted = cursor.rowcount > 0

        return deleted

    except Exception as error:

        print(
            "Error deleting patient:",
            error
        )

        return False

    finally:

        connection.close()


# ============================================================
# CREATE EXERCISE SESSION
# ============================================================

def create_session(
    patient_id,
    exercise,
    duration_seconds=0,
    total_repetitions=0,
    correct_repetitions=0,
    incorrect_repetitions=0,
    performance_score=0
):
    """Save a completed exercise session."""

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO exercise_sessions (
            patient_id,
            exercise,
            session_date,
            duration_seconds,
            total_repetitions,
            correct_repetitions,
            incorrect_repetitions,
            performance_score
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        patient_id,
        exercise,
        datetime.now().strftime(
            "%Y-%m-%d %H:%M:%S"
        ),
        duration_seconds,
        total_repetitions,
        correct_repetitions,
        incorrect_repetitions,
        performance_score
    ))

    session_id = cursor.lastrowid

    connection.commit()
    connection.close()

    print(
        "Exercise session saved.",
        "Session ID:",
        session_id
    )

    return session_id


# ============================================================
# SAVE EXERCISE RESULT
# ============================================================

def save_result(
    session_id,
    prediction,
    confidence,
    feedback,
    joint_angle=None
):
    """Save individual AI evaluation result."""

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO exercise_results (
            session_id,
            prediction,
            confidence,
            feedback,
            joint_angle,
            timestamp
        )
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        session_id,
        prediction,
        confidence,
        feedback,
        joint_angle,
        datetime.now().strftime(
            "%Y-%m-%d %H:%M:%S"
        )
    ))

    connection.commit()
    connection.close()


# ============================================================
# GET PATIENT SESSIONS
# ============================================================

def get_patient_sessions(patient_id):
    """Return all exercise sessions for a patient."""

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT *
        FROM exercise_sessions
        WHERE patient_id = ?
        ORDER BY session_date DESC
    """, (patient_id,))

    sessions = cursor.fetchall()

    connection.close()

    return [
        dict(session)
        for session in sessions
    ]


# ============================================================
# GET SINGLE SESSION
# ============================================================

def get_session(session_id):
    """Return one exercise session."""

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT *
        FROM exercise_sessions
        WHERE session_id = ?
    """, (session_id,))

    session = cursor.fetchone()

    connection.close()

    if session:
        return dict(session)

    return None


# ============================================================
# GET SESSION RESULTS
# ============================================================

def get_session_results(session_id):
    """Return all AI results for a session."""

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT *
        FROM exercise_results
        WHERE session_id = ?
        ORDER BY timestamp ASC
    """, (session_id,))

    results = cursor.fetchall()

    connection.close()

    return [
        dict(result)
        for result in results
    ]


# ============================================================
# GET PATIENT PROGRESS
# ============================================================

def get_patient_progress(patient_id):
    """
    Return previous exercise sessions.
    Used for progress monitoring.
    """

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            session_id,
            exercise,
            session_date,
            duration_seconds,
            total_repetitions,
            correct_repetitions,
            incorrect_repetitions,
            performance_score
        FROM exercise_sessions
        WHERE patient_id = ?
        ORDER BY session_date ASC
    """, (patient_id,))

    progress = cursor.fetchall()

    connection.close()

    return [
        dict(row)
        for row in progress
    ]


# ============================================================
# DATABASE STATISTICS
# ============================================================

def get_database_statistics():

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT COUNT(*)
        FROM patients
    """)

    patient_count = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COUNT(*)
        FROM exercise_sessions
    """)

    session_count = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COUNT(*)
        FROM exercise_results
    """)

    result_count = cursor.fetchone()[0]

    connection.close()

    return {
        "patients": patient_count,
        "sessions": session_count,
        "results": result_count
    }


# ============================================================
# TEST DATABASE
# ============================================================

if __name__ == "__main__":

    print()
    print("==============================================")
    print("       AI PHYSIOTHERAPY DATABASE")
    print("==============================================")
    print()

    initialize_database()

    # --------------------------------------------------------
    # Test patient
    # --------------------------------------------------------

    test_patient_id = "P001"

    existing_patient = get_patient(
        test_patient_id
    )

    if existing_patient is None:

        add_patient(
            patient_id="P001",
            patient_name="Test Patient",
            age=25,
            gender="Female",
            phone="9876543210"
        )

    else:

        print(
            "Test patient already exists."
        )

    # --------------------------------------------------------
    # Display patient
    # --------------------------------------------------------

    patient = get_patient(
        test_patient_id
    )

    print()
    print("Patient Details:")
    print(patient)

    # --------------------------------------------------------
    # Display all patients
    # --------------------------------------------------------

    print()
    print("All Patients:")

    patients = get_all_patients()

    for item in patients:

        print(
            item["patient_id"],
            "-",
            item["patient_name"]
        )

    # --------------------------------------------------------
    # Database statistics
    # --------------------------------------------------------

    statistics = (
        get_database_statistics()
    )

    print()
    print("Database Statistics:")
    print(
        "Patients:",
        statistics["patients"]
    )

    print(
        "Sessions:",
        statistics["sessions"]
    )

    print(
        "Results:",
        statistics["results"]
    )

    print()
    print("Database test completed successfully.")