import os
import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime


# ============================================================
# DATABASE
# ============================================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE_FILE = os.path.join(BASE_DIR, "physiotherapy.db")


def get_connection():
    return sqlite3.connect(DATABASE_FILE)


# ============================================================
# INITIALIZE PROGRESS / SESSION TABLES
# ============================================================

def initialize_progress_table():

    conn = get_connection()
    cursor = conn.cursor()

    # --------------------------------------------------------
    # Create sessions table
    # --------------------------------------------------------

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS sessions (
            session_id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id TEXT NOT NULL,
            exercise TEXT NOT NULL,
            start_time TEXT,
            end_time TEXT,
            FOREIGN KEY(patient_id)
            REFERENCES patients(patient_id)
        )
    """)

    # --------------------------------------------------------
    # Existing exercise_results table is preserved.
    # Add missing columns if necessary.
    # --------------------------------------------------------

    cursor.execute("""
        PRAGMA table_info(exercise_results)
    """)

    columns = cursor.fetchall()

    column_names = [row[1] for row in columns]

    # If exercise_results doesn't exist, create it
    if not column_names:

        cursor.execute("""
            CREATE TABLE exercise_results (

                result_id INTEGER PRIMARY KEY AUTOINCREMENT,

                session_id INTEGER NOT NULL,

                prediction TEXT NOT NULL,

                confidence REAL DEFAULT 0,

                feedback TEXT,

                joint_angle REAL,

                timestamp TEXT NOT NULL,

                patient_id TEXT,

                exercise TEXT,

                repetitions INTEGER DEFAULT 0,

                correct_repetitions INTEGER DEFAULT 0,

                incorrect_repetitions INTEGER DEFAULT 0,

                performance_score REAL DEFAULT 0,

                duration_seconds INTEGER DEFAULT 0,

                session_date TIMESTAMP
            )
        """)

    else:

        # ----------------------------------------------------
        # Add optional columns if missing
        # ----------------------------------------------------

        optional_columns = {

            "patient_id":
                "ALTER TABLE exercise_results ADD COLUMN patient_id TEXT",

            "exercise":
                "ALTER TABLE exercise_results ADD COLUMN exercise TEXT",

            "repetitions":
                "ALTER TABLE exercise_results ADD COLUMN repetitions INTEGER DEFAULT 0",

            "correct_repetitions":
                "ALTER TABLE exercise_results ADD COLUMN correct_repetitions INTEGER DEFAULT 0",

            "incorrect_repetitions":
                "ALTER TABLE exercise_results ADD COLUMN incorrect_repetitions INTEGER DEFAULT 0",

            "performance_score":
                "ALTER TABLE exercise_results ADD COLUMN performance_score REAL DEFAULT 0",

            "duration_seconds":
                "ALTER TABLE exercise_results ADD COLUMN duration_seconds INTEGER DEFAULT 0",

            "session_date":
                "ALTER TABLE exercise_results ADD COLUMN session_date TIMESTAMP"
        }

        for column, sql in optional_columns.items():

            if column not in column_names:

                try:
                    cursor.execute(sql)
                except sqlite3.OperationalError:
                    pass


    conn.commit()
    conn.close()


# ============================================================
# PATIENTS
# ============================================================

def get_saved_patients():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT patient_id, patient_name
        FROM patients
        ORDER BY patient_id
    """)

    patients = cursor.fetchall()

    conn.close()

    return patients


def get_all_patients():

    return get_saved_patients()


# ============================================================
# CREATE SESSION
# ============================================================

def create_session(patient_id, exercise):

    initialize_progress_table()

    conn = get_connection()
    cursor = conn.cursor()

    try:

        # ----------------------------------------------------
        # Verify patient
        # ----------------------------------------------------

        cursor.execute("""
            SELECT patient_id
            FROM patients
            WHERE patient_id = ?
        """, (patient_id,))

        patient = cursor.fetchone()

        if patient is None:

            raise ValueError(
                f"Patient '{patient_id}' is not registered."
            )


        # ----------------------------------------------------
        # Create session
        # ----------------------------------------------------

        start_time = datetime.now().strftime(
            "%Y-%m-%d %H:%M:%S"
        )

        cursor.execute("""
            INSERT INTO sessions (
                patient_id,
                exercise,
                start_time
            )
            VALUES (?, ?, ?)
        """, (
            patient_id,
            exercise,
            start_time
        ))

        session_id = cursor.lastrowid

        conn.commit()

        print(
            f"Session created successfully. "
            f"Session ID: {session_id}"
        )

        return session_id

    except Exception:

        conn.rollback()
        raise

    finally:

        conn.close()


# ============================================================
# SAVE EXERCISE RESULT
# ============================================================

def save_exercise_result(
    patient_id,
    exercise,
    repetitions,
    correct_repetitions,
    incorrect_repetitions,
    performance_score,
    duration_seconds
):

    initialize_progress_table()

    conn = get_connection()
    cursor = conn.cursor()

    try:

        # ----------------------------------------------------
        # Verify patient
        # ----------------------------------------------------

        cursor.execute("""
            SELECT patient_id
            FROM patients
            WHERE patient_id = ?
        """, (patient_id,))

        patient = cursor.fetchone()

        if patient is None:

            raise ValueError(
                f"Patient '{patient_id}' is not registered."
            )


        # ----------------------------------------------------
        # Create session directly using same connection
        # ----------------------------------------------------

        start_time = datetime.now().strftime(
            "%Y-%m-%d %H:%M:%S"
        )

        cursor.execute("""
            INSERT INTO sessions (
                patient_id,
                exercise,
                start_time
            )
            VALUES (?, ?, ?)
        """, (
            patient_id,
            exercise,
            start_time
        ))

        session_id = cursor.lastrowid


        # ----------------------------------------------------
        # Save exercise result
        # ----------------------------------------------------

        timestamp = datetime.now().strftime(
            "%Y-%m-%d %H:%M:%S"
        )


        prediction = (
            "CORRECT"
            if int(correct_repetitions or 0)
            >= int(incorrect_repetitions or 0)
            else "INCORRECT"
        )


        cursor.execute("""
            INSERT INTO exercise_results (
                session_id,
                prediction,
                confidence,
                feedback,
                joint_angle,
                timestamp,
                patient_id,
                exercise,
                repetitions,
                correct_repetitions,
                incorrect_repetitions,
                performance_score,
                duration_seconds,
                session_date
            )
            VALUES (
                ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?
            )
        """, (
            session_id,
            prediction,
            0,
            "",
            0,
            timestamp,
            patient_id,
            exercise,
            int(repetitions or 0),
            int(correct_repetitions or 0),
            int(incorrect_repetitions or 0),
            float(performance_score or 0),
            int(duration_seconds or 0),
            timestamp
        ))


        result_id = cursor.lastrowid


        # ----------------------------------------------------
        # Update session end time
        # ----------------------------------------------------

        cursor.execute("""
            UPDATE sessions
            SET end_time = ?
            WHERE session_id = ?
        """, (
            timestamp,
            session_id
        ))


        conn.commit()


        print()
        print("=" * 50)
        print("EXERCISE RESULT SAVED")
        print("=" * 50)
        print("Patient ID       :", patient_id)
        print("Exercise         :", exercise)
        print("Session ID       :", session_id)
        print("Result ID        :", result_id)
        print("Repetitions      :", repetitions)
        print("Correct          :", correct_repetitions)
        print("Incorrect        :", incorrect_repetitions)
        print("Performance      :", performance_score)
        print("Duration         :", duration_seconds)
        print("=" * 50)


        return result_id


    except Exception:

        conn.rollback()

        raise

    finally:

        conn.close()


# ============================================================
# GET PATIENT RESULTS
# ============================================================

def get_patient_results(patient_id):

    initialize_progress_table()

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            result_id,
            session_id,
            patient_id,
            exercise,
            repetitions,
            correct_repetitions,
            incorrect_repetitions,
            performance_score,
            duration_seconds,
            session_date
        FROM exercise_results
        WHERE patient_id = ?
        ORDER BY result_id DESC
    """, (patient_id,))

    results = cursor.fetchall()

    conn.close()

    return results


# ============================================================
# GET PATIENT PROGRESS
# ============================================================

def get_patient_progress(patient_id):

    initialize_progress_table()

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            COUNT(*),
            COALESCE(SUM(repetitions), 0),
            COALESCE(SUM(correct_repetitions), 0),
            COALESCE(SUM(incorrect_repetitions), 0),
            COALESCE(AVG(performance_score), 0),
            COALESCE(SUM(duration_seconds), 0)
        FROM exercise_results
        WHERE patient_id = ?
    """, (patient_id,))

    row = cursor.fetchone()

    conn.close()

    return {
        "total_sessions": row[0] or 0,
        "total_repetitions": row[1] or 0,
        "correct_repetitions": row[2] or 0,
        "incorrect_repetitions": row[3] or 0,
        "average_score": round(row[4] or 0, 2),
        "total_duration": row[5] or 0
    }


# ============================================================
# DELETE RESULT
# ============================================================

def delete_result(result_id):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        DELETE FROM exercise_results
        WHERE result_id = ?
    """, (result_id,))

    deleted = cursor.rowcount > 0

    conn.commit()
    conn.close()

    return deleted


# ============================================================
# PROGRESS MONITORING GUI
# ============================================================

class ProgressMonitoring:

    def __init__(self, parent):

        self.parent = parent

        self.window = tk.Toplevel(parent)

        self.window.title(
            "AI Physiotherapy - Progress Monitoring"
        )

        self.window.geometry("1150x700")

        self.window.minsize(1000, 650)

        self.selected_patient = tk.StringVar()

        self.patient_map = {}

        initialize_progress_table()

        self.create_ui()

        self.load_patients()


    # ========================================================
    # UI
    # ========================================================

    def create_ui(self):

        header = tk.Frame(
            self.window,
            bg="#172554",
            height=80
        )

        header.pack(fill="x")

        tk.Label(
            header,
            text="PROGRESS MONITORING",
            font=("Times New Roman", 22, "bold"),
            fg="white",
            bg="#172554"
        ).pack(pady=(15, 2))

        tk.Label(
            header,
            text="Track patient exercise performance",
            font=("Times New Roman", 12),
            fg="white",
            bg="#172554"
        ).pack()


        # ----------------------------------------------------
        # Patient selection
        # ----------------------------------------------------

        selection = tk.Frame(
            self.window,
            bg="#F4F7FB"
        )

        selection.pack(
            fill="x",
            padx=25,
            pady=20
        )


        tk.Label(
            selection,
            text="Select Patient:",
            font=("Times New Roman", 14, "bold"),
            bg="#F4F7FB"
        ).pack(side="left")


        self.patient_dropdown = ttk.Combobox(
            selection,
            textvariable=self.selected_patient,
            state="readonly",
            width=35,
            font=("Times New Roman", 12)
        )

        self.patient_dropdown.pack(
            side="left",
            padx=15
        )

        self.patient_dropdown.bind(
            "<<ComboboxSelected>>",
            lambda event: self.load_progress()
        )


        ttk.Button(
            selection,
            text="Refresh",
            command=self.load_patients
        ).pack(side="left")


        # ----------------------------------------------------
        # Summary
        # ----------------------------------------------------

        summary = tk.Frame(
            self.window,
            bg="#F4F7FB"
        )

        summary.pack(
            fill="x",
            padx=25
        )


        self.session_label = self.create_card(
            summary,
            "Total Sessions"
        )

        self.rep_label = self.create_card(
            summary,
            "Total Repetitions"
        )

        self.correct_label = self.create_card(
            summary,
            "Correct Repetitions"
        )

        self.score_label = self.create_card(
            summary,
            "Average Score"
        )


        # ----------------------------------------------------
        # History
        # ----------------------------------------------------

        history = tk.Frame(
            self.window,
            bg="#F4F7FB"
        )

        history.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=20
        )


        tk.Label(
            history,
            text="Exercise History",
            font=("Times New Roman", 16, "bold"),
            bg="#F4F7FB"
        ).pack(anchor="w", pady=(0, 10))


        table_frame = tk.Frame(history)

        table_frame.pack(
            fill="both",
            expand=True
        )


        columns = (
            "result_id",
            "exercise",
            "repetitions",
            "correct",
            "incorrect",
            "score",
            "duration",
            "date"
        )


        self.tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings"
        )


        headings = {
            "result_id": "Result ID",
            "exercise": "Exercise",
            "repetitions": "Repetitions",
            "correct": "Correct",
            "incorrect": "Incorrect",
            "score": "Score",
            "duration": "Duration",
            "date": "Date"
        }


        for column in columns:

            self.tree.heading(
                column,
                text=headings[column]
            )

            self.tree.column(
                column,
                width=120,
                anchor="center"
            )


        scrollbar = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=self.tree.yview
        )

        self.tree.configure(
            yscrollcommand=scrollbar.set
        )


        self.tree.pack(
            side="left",
            fill="both",
            expand=True
        )

        scrollbar.pack(
            side="right",
            fill="y"
        )


    # ========================================================
    # CARD
    # ========================================================

    def create_card(self, parent, title):

        card = tk.Frame(
            parent,
            bg="white",
            relief="solid",
            borderwidth=1,
            height=100
        )

        card.pack(
            side="left",
            fill="x",
            expand=True,
            padx=5
        )

        card.pack_propagate(False)


        tk.Label(
            card,
            text=title,
            font=("Times New Roman", 11),
            bg="white"
        ).pack(pady=(15, 5))


        value = tk.Label(
            card,
            text="0",
            font=("Times New Roman", 20, "bold"),
            bg="white"
        )

        value.pack()

        return value


    # ========================================================
    # LOAD PATIENTS
    # ========================================================

    def load_patients(self):

        try:

            patients = get_saved_patients()

            self.patient_map.clear()

            values = []


            for patient_id, patient_name in patients:

                display = f"{patient_id} - {patient_name}"

                values.append(display)

                self.patient_map[display] = patient_id


            self.patient_dropdown["values"] = values


            if values:

                if self.selected_patient.get() not in values:

                    self.selected_patient.set(values[0])

                self.load_progress()

            else:

                self.selected_patient.set("")

                self.clear_progress()


        except Exception as e:

            messagebox.showerror(
                "Database Error",
                str(e)
            )


    # ========================================================
    # GET PATIENT ID
    # ========================================================

    def get_selected_patient_id(self):

        return self.patient_map.get(
            self.selected_patient.get()
        )


    # ========================================================
    # LOAD PROGRESS
    # ========================================================

    def load_progress(self):

        patient_id = self.get_selected_patient_id()

        if not patient_id:

            self.clear_progress()

            return


        try:

            progress = get_patient_progress(
                patient_id
            )


            self.session_label.config(
                text=str(
                    progress["total_sessions"]
                )
            )

            self.rep_label.config(
                text=str(
                    progress["total_repetitions"]
                )
            )

            self.correct_label.config(
                text=str(
                    progress["correct_repetitions"]
                )
            )

            self.score_label.config(
                text=f"{progress['average_score']:.1f}%"
            )


            # Clear table

            for item in self.tree.get_children():

                self.tree.delete(item)


            results = get_patient_results(
                patient_id
            )


            for row in results:

                (
                    result_id,
                    session_id,
                    patient_id,
                    exercise,
                    repetitions,
                    correct,
                    incorrect,
                    score,
                    duration,
                    date
                ) = row


                self.tree.insert(
                    "",
                    "end",
                    values=(
                        result_id,
                        exercise,
                        repetitions,
                        correct,
                        incorrect,
                        f"{score:.1f}%",
                        f"{duration}s",
                        date
                    )
                )


        except Exception as e:

            messagebox.showerror(
                "Progress Error",
                str(e)
            )


    # ========================================================
    # CLEAR
    # ========================================================

    def clear_progress(self):

        self.session_label.config(text="0")

        self.rep_label.config(text="0")

        self.correct_label.config(text="0")

        self.score_label.config(text="0%")


        for item in self.tree.get_children():

            self.tree.delete(item)


# ============================================================
# OPEN WINDOW
# ============================================================

def open_progress_monitoring(parent):

    ProgressMonitoring(parent)


# ============================================================
# TEST
# ============================================================

if __name__ == "__main__":

    print("=" * 55)
    print("AI PHYSIOTHERAPY PROGRESS MONITORING")
    print("=" * 55)

    initialize_progress_table()

    print("\nDatabase:")
    print(DATABASE_FILE)

    print("\nPatients:")

    for patient in get_saved_patients():

        print(
            f"{patient[0]} - {patient[1]}"
        )

    print("\nSessions table initialized successfully.")

    print("\nTest completed.")