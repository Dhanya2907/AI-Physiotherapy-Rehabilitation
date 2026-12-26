import os
import sqlite3
import base64
import time
from datetime import datetime

import cv2
import numpy as np
import joblib

from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    jsonify,
    session
)

from movement_analysis import (
    MovementAnalyzer,
    normalize_exercise
)


# ============================================================
# OPTIONAL MEDIAPIPE
# ============================================================

try:
    import mediapipe as mp

    BaseOptions = mp.tasks.BaseOptions
    VisionRunningMode = mp.tasks.vision.RunningMode
    PoseLandmarker = mp.tasks.vision.PoseLandmarker
    PoseLandmarkerOptions = mp.tasks.vision.PoseLandmarkerOptions

    MEDIAPIPE_AVAILABLE = True
    MEDIAPIPE_ERROR = ""

except Exception as e:

    MEDIAPIPE_AVAILABLE = False
    MEDIAPIPE_ERROR = str(e)


# ============================================================
# FLASK
# ============================================================

app = Flask(__name__)

app.secret_key = os.environ.get("FLASK_SECRET_KEY") or os.urandom(32)


# ============================================================
# PATHS
# ============================================================

BASE_DIR = os.path.dirname(
    os.path.abspath(__file__)
)

DATABASE_FILE = os.path.join(
    BASE_DIR,
    "physiotherapy.db"
)

MODEL_FILE = os.path.join(
    BASE_DIR,
    "physiotherapy_model.pkl"
)

POSE_MODEL_FILE = os.path.join(
    BASE_DIR,
    "pose_landmarker_full.task"
)


# ============================================================
# EXERCISES
# ============================================================

EXERCISES = [
    {
        "name": "Arm Raise",
        "description":
            "Raise the arm upward with controlled movement.",
        "icon": "💪"
    },
    {
        "name": "Knee Extension",
        "description":
            "Extend the knee slowly and maintain controlled movement.",
        "icon": "🦵"
    },
    {
        "name": "Sit To Stand",
        "description":
            "Perform a controlled sit-to-stand movement.",
        "icon": "🪑"
    }
]


# ============================================================
# GLOBAL OBJECTS
# ============================================================

AI_MODEL = None
MODEL_FEATURES = None
POSE_LANDMARKER = None


# ============================================================
# ACTIVE ANALYZERS
# ============================================================

MOVEMENT_ANALYZERS = {}

LAST_CONFIDENCE = {}


# ============================================================
# DATABASE
# ============================================================

def get_db_connection():

    conn = sqlite3.connect(
        DATABASE_FILE
    )

    conn.row_factory = sqlite3.Row

    return conn


def initialize_database():

    conn = get_db_connection()

    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS patients (
            patient_id TEXT PRIMARY KEY,
            patient_name TEXT NOT NULL,
            age INTEGER,
            gender TEXT,
            phone TEXT,
            created_date TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS sessions (
            session_id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id TEXT NOT NULL,
            exercise TEXT NOT NULL,
            start_time TEXT,
            end_time TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS exercise_results (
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

    conn.commit()
    conn.close()

    print("Database initialized successfully.")


# ============================================================
# PATIENT FUNCTIONS
# ============================================================

def get_all_patients():

    conn = get_db_connection()

    rows = conn.execute("""
        SELECT *
        FROM patients
        ORDER BY patient_id
    """).fetchall()

    conn.close()

    return rows


def get_patient(patient_id):

    conn = get_db_connection()

    row = conn.execute("""
        SELECT *
        FROM patients
        WHERE patient_id = ?
    """, (
        patient_id,
    )).fetchone()

    conn.close()

    return row


# ============================================================
# AI MODEL
# ============================================================

def load_ai_model():

    global AI_MODEL
    global MODEL_FEATURES

    if not os.path.exists(MODEL_FILE):

        print(
            "AI model not found:",
            MODEL_FILE
        )

        return False

    try:

        loaded = joblib.load(
            MODEL_FILE
        )

        if isinstance(loaded, dict):

            AI_MODEL = loaded.get(
                "model"
            )

            MODEL_FEATURES = (
                loaded.get("features")
                or loaded.get("feature_columns")
            )

        else:

            AI_MODEL = loaded

            if hasattr(
                AI_MODEL,
                "feature_names_in_"
            ):

                MODEL_FEATURES = list(
                    AI_MODEL.feature_names_in_
                )

        print(
            "AI model loaded successfully."
        )

        if MODEL_FEATURES:

            print(
                "Model features:",
                len(MODEL_FEATURES)
            )

        return AI_MODEL is not None

    except Exception as e:

        print(
            "AI model loading error:",
            e
        )

        return False


# ============================================================
# POSE MODEL
# ============================================================

def load_pose_model():

    global POSE_LANDMARKER

    if not MEDIAPIPE_AVAILABLE:

        print(
            "MediaPipe unavailable."
        )

        return False

    if not os.path.exists(
        POSE_MODEL_FILE
    ):

        print(
            "Pose model not found:",
            POSE_MODEL_FILE
        )

        return False

    try:

        options = PoseLandmarkerOptions(

            base_options=BaseOptions(
                model_asset_path=POSE_MODEL_FILE
            ),

            running_mode=VisionRunningMode.IMAGE,

            num_poses=1,

            min_pose_detection_confidence=0.5,

            min_pose_presence_confidence=0.5,

            min_tracking_confidence=0.5
        )

        POSE_LANDMARKER = (
            PoseLandmarker.create_from_options(
                options
            )
        )

        print(
            "MediaPipe Pose Landmarker loaded."
        )

        return True

    except Exception as e:

        print(
            "Pose model loading error:",
            e
        )

        return False


# ============================================================
# POSE FEATURE EXTRACTION
# ============================================================

def extract_pose_features(image):

    if POSE_LANDMARKER is None:

        return None, None

    try:

        rgb = cv2.cvtColor(
            image,
            cv2.COLOR_BGR2RGB
        )

        mp_image = mp.Image(
            image_format=mp.ImageFormat.SRGB,
            data=rgb
        )

        result = POSE_LANDMARKER.detect(
            mp_image
        )

        if not result.pose_landmarks:

            return None, None

        landmarks = result.pose_landmarks[0]

        values = []

        for landmark in landmarks:

            values.extend([
                float(landmark.x),
                float(landmark.y),
                float(landmark.z),
                float(
                    getattr(
                        landmark,
                        "visibility",
                        1.0
                    )
                )
            ])

        return (
            np.array(
                values,
                dtype=np.float32
            ),
            landmarks
        )

    except Exception as e:

        print(
            "Pose extraction error:",
            e
        )

        return None, None


# ============================================================
# LANDMARK COORDINATES
# ============================================================

def serialize_landmarks(landmarks):

    if landmarks is None:

        return []

    output = []

    for index, landmark in enumerate(landmarks):

        output.append({
            "index": index,
            "x": round(
                float(landmark.x),
                5
            ),
            "y": round(
                float(landmark.y),
                5
            ),
            "z": round(
                float(landmark.z),
                5
            ),
            "visibility": round(
                float(
                    getattr(
                        landmark,
                        "visibility",
                        1.0
                    )
                ),
                5
            )
        })

    return output


# ============================================================
# MODEL INPUT
# ============================================================

def prepare_model_input(
    raw_features
):

    if raw_features is None:

        return None

    data = raw_features.reshape(
        1,
        -1
    )

    if MODEL_FEATURES is not None:

        expected = len(
            MODEL_FEATURES
        )

        current = data.shape[1]

        if current < expected:

            padding = np.zeros(
                (
                    1,
                    expected - current
                ),
                dtype=np.float32
            )

            data = np.concatenate(
                [
                    data,
                    padding
                ],
                axis=1
            )

        elif current > expected:

            data = data[
                :,
                :expected
            ]

    return data


# ============================================================
# AI PREDICTION
# ============================================================

def predict_movement(
    features
):

    if AI_MODEL is None:

        return {
            "prediction": "UNKNOWN",
            "confidence": 0.0
        }

    try:

        X = prepare_model_input(
            features
        )

        if X is None:

            return {
                "prediction": "UNKNOWN",
                "confidence": 0.0
            }

        prediction = AI_MODEL.predict(
            X
        )[0]

        confidence = 0.0

        if hasattr(
            AI_MODEL,
            "predict_proba"
        ):

            probabilities = (
                AI_MODEL.predict_proba(X)[0]
            )

            confidence = float(
                np.max(
                    probabilities
                ) * 100
            )

        return {
            "prediction":
                str(prediction).upper(),

            "confidence":
                round(
                    confidence,
                    2
                )
        }

    except Exception as e:

        print(
            "Prediction error:",
            e
        )

        return {
            "prediction": "UNKNOWN",
            "confidence": 0.0
        }


# ============================================================
# ANALYZER KEY
# ============================================================

def get_analyzer_key():

    return session.get(
        "analyzer_key"
    )


# ============================================================
# ACTIVE ANALYZER
# ============================================================

def get_active_analyzer():

    key = get_analyzer_key()

    if not key:

        return None

    return MOVEMENT_ANALYZERS.get(
        key
    )


# ============================================================
# CREATE ANALYZER
# ============================================================

def create_analyzer_session(
    patient_id,
    exercise
):

    key = (
        f"{patient_id}_"
        f"{normalize_exercise(exercise)}_"
        f"{time.time_ns()}"
    )

    analyzer = MovementAnalyzer(
        exercise
    )

    MOVEMENT_ANALYZERS[key] = analyzer

    LAST_CONFIDENCE[key] = 0.0

    session["analyzer_key"] = key

    return key, analyzer


# ============================================================
# REMOVE ANALYZER
# ============================================================

def remove_analyzer():

    key = get_analyzer_key()

    if key:

        MOVEMENT_ANALYZERS.pop(
            key,
            None
        )

        LAST_CONFIDENCE.pop(
            key,
            None
        )

    session.pop(
        "analyzer_key",
        None
    )


# ============================================================
# DASHBOARD
# ============================================================

def get_dashboard_statistics():

    conn = get_db_connection()

    total_patients = conn.execute(
        "SELECT COUNT(*) FROM patients"
    ).fetchone()[0]

    total_sessions = conn.execute(
        "SELECT COUNT(*) FROM sessions"
    ).fetchone()[0]

    total_exercises = conn.execute(
        "SELECT COUNT(*) FROM exercise_results"
    ).fetchone()[0]

    average_performance = conn.execute("""
        SELECT AVG(performance_score)
        FROM exercise_results
        WHERE performance_score > 0
    """).fetchone()[0]

    total_correct = conn.execute("""
        SELECT COALESCE(
            SUM(correct_repetitions),
            0
        )
        FROM exercise_results
    """).fetchone()[0]

    total_reps = conn.execute("""
        SELECT COALESCE(
            SUM(repetitions),
            0
        )
        FROM exercise_results
    """).fetchone()[0]

    conn.close()

    return {
        "total_patients":
            total_patients,

        "total_sessions":
            total_sessions,

        "total_exercises":
            total_exercises,

        "average_performance":
            round(
                average_performance or 0,
                1
            ),

        "total_correct":
            total_correct,

        "total_reps":
            total_reps
    }


def get_recent_results(limit=8):

    conn = get_db_connection()

    rows = conn.execute("""
        SELECT *
        FROM exercise_results
        ORDER BY result_id DESC
        LIMIT ?
    """, (
        limit,
    )).fetchall()

    conn.close()

    return rows


# ============================================================
# DASHBOARD ROUTE
# ============================================================

@app.route("/")
@app.route("/dashboard")
def dashboard():

    return render_template(
        "dashboard.html",
        statistics=
            get_dashboard_statistics(),
        patients=
            get_all_patients(),
        recent_results=
            get_recent_results()
    )


# ============================================================
# PATIENT ROUTES
# ============================================================

@app.route("/patients")
def patients():

    return render_template(
        "patients.html",
        patients=get_all_patients()
    )


@app.route(
    "/patients/add",
    methods=["POST"]
)
def add_patient():

    patient_id = request.form.get(
        "patient_id",
        ""
    ).strip()

    patient_name = request.form.get(
        "patient_name",
        ""
    ).strip()

    age = request.form.get(
        "age",
        0
    )

    gender = request.form.get(
        "gender",
        ""
    ).strip()

    phone = request.form.get(
        "phone",
        ""
    ).strip()

    if not patient_id or not patient_name:

        return redirect(
            url_for("patients")
        )

    try:

        age = int(age)

    except Exception:

        age = 0

    conn = get_db_connection()

    try:

        conn.execute("""
            INSERT INTO patients
            (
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

        conn.commit()

    except sqlite3.IntegrityError:

        print(
            "Patient ID already exists."
        )

    conn.close()

    return redirect(
        url_for("patients")
    )


@app.route(
    "/patients/delete/<patient_id>"
)
def delete_patient(
    patient_id
):

    conn = get_db_connection()

    conn.execute("""
        DELETE FROM exercise_results
        WHERE patient_id = ?
    """, (
        patient_id,
    ))

    conn.execute("""
        DELETE FROM sessions
        WHERE patient_id = ?
    """, (
        patient_id,
    ))

    conn.execute("""
        DELETE FROM patients
        WHERE patient_id = ?
    """, (
        patient_id,
    ))

    conn.commit()
    conn.close()

    return redirect(
        url_for("patients")
    )


# ============================================================
# EXERCISES
# ============================================================

@app.route("/exercises")
def exercises():

    return render_template(
        "exercises.html",
        available_videos={f for f in ("arm_extension.mp4", "knee_extension.mp4", "sit_to_stand.mp4")
                          if os.path.isfile(os.path.join(app.static_folder, "videos", f))},
        patients=get_all_patients(),
        exercises=EXERCISES
    )


@app.route(
    "/start-exercise",
    methods=["POST"]
)
def start_exercise():

    patient_id = request.form.get(
        "patient_id",
        ""
    ).strip()

    exercise = request.form.get(
        "exercise",
        ""
    ).strip()

    patient = get_patient(
        patient_id
    )

    valid_exercise = any(
        item["name"] == exercise
        for item in EXERCISES
    )

    if not patient or not valid_exercise:

        return redirect(
            url_for("exercises")
        )

    session["patient_id"] = patient_id
    session["exercise"] = exercise

    return redirect(
        url_for("live_detection")
    )


# ============================================================
# LIVE PAGE
# ============================================================

@app.route(
    "/live-detection"
)
def live_detection():

    patient_id = session.get(
        "patient_id"
    )

    exercise = session.get(
        "exercise"
    )

    if not patient_id or not exercise:

        return redirect(
            url_for("exercises")
        )

    patient = get_patient(
        patient_id
    )

    return render_template(
        "live_detection.html",
        patient=patient,
        exercise=exercise
    )


# ============================================================
# START SESSION
# ============================================================

@app.route(
    "/api/session/start",
    methods=["POST"]
)
def api_start_session():

    data = request.get_json(
        silent=True
    ) or {}

    patient_id = data.get(
        "patient_id"
    )

    exercise = data.get(
        "exercise"
    )

    if not patient_id or not exercise:

        return jsonify({
            "success": False,
            "message":
                "Patient and exercise are required."
        }), 400

    patient = get_patient(
        patient_id
    )

    if not patient:

        return jsonify({
            "success": False,
            "message":
                "Patient not found."
        }), 404

    valid_exercise = any(
        item["name"] == exercise
        for item in EXERCISES
    )

    if not valid_exercise:

        return jsonify({
            "success": False,
            "message":
                "Invalid exercise."
        }), 400

    remove_analyzer()

    analyzer_key, analyzer = (
        create_analyzer_session(
            patient_id,
            exercise
        )
    )

    start_time = datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    conn = get_db_connection()

    cursor = conn.execute("""
        INSERT INTO sessions
        (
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
    conn.close()

    session["active_session_id"] = (
        session_id
    )

    return jsonify({
        "success": True,
        "session_id": session_id,
        "analyzer_key": analyzer_key,
        "start_time": start_time
    })


# ============================================================
# ANALYZE CAMERA FRAME
# ============================================================

@app.route(
    "/api/analyze-frame",
    methods=["POST"]
)
def analyze_frame():

    try:

        data = request.get_json(
            silent=True
        ) or {}

        image_data = data.get(
            "image"
        )

        exercise = data.get(
            "exercise"
        )

        if not image_data:

            return jsonify({
                "success": False,
                "message":
                    "No image received."
            }), 400

        analyzer = get_active_analyzer()

        if analyzer is None:

            patient_id = session.get(
                "patient_id"
            )

            if not patient_id or not exercise:

                return jsonify({
                    "success": False,
                    "message":
                        "Movement analysis session not started."
                }), 400

            _, analyzer = (
                create_analyzer_session(
                    patient_id,
                    exercise
                )
            )

        # ----------------------------------------------------
        # Decode image
        # ----------------------------------------------------

        if "," in image_data:

            image_data = image_data.split(
                ",",
                1
            )[1]

        image_bytes = base64.b64decode(
            image_data
        )

        np_array = np.frombuffer(
            image_bytes,
            np.uint8
        )

        frame = cv2.imdecode(
            np_array,
            cv2.IMREAD_COLOR
        )

        if frame is None:

            return jsonify({
                "success": False,
                "message":
                    "Invalid camera frame."
            }), 400

        # ----------------------------------------------------
        # MediaPipe
        # ----------------------------------------------------

        features, landmarks = (
            extract_pose_features(
                frame
            )
        )

        # ----------------------------------------------------
        # NO POSE
        # ----------------------------------------------------

        if features is None:

            status = analyzer.update(
                None,
                None
            )

            return jsonify({
                **status,

                "success": True,

                "detected": False,

                "prediction": "NO POSE",

                "ai_prediction": "NO POSE",

                "confidence": 0.0,

                "landmarks": [],

                "coordinates": [],

                "message":
                    "Full body not detected."
            })

        # ----------------------------------------------------
        # AI
        # ----------------------------------------------------

        ai_result = predict_movement(
            features
        )

        prediction = ai_result[
            "prediction"
        ]

        confidence = ai_result[
            "confidence"
        ]

        # ----------------------------------------------------
        # SAVE LAST CONFIDENCE
        # ----------------------------------------------------

        analyzer_key = get_analyzer_key()

        if analyzer_key:

            LAST_CONFIDENCE[
                analyzer_key
            ] = confidence

        # ----------------------------------------------------
        # EXACT MOVEMENT ANALYZER
        # ----------------------------------------------------

        status = analyzer.update(
            landmarks,
            prediction
        )

        # ----------------------------------------------------
        # LANDMARK DATA
        # ----------------------------------------------------

        landmark_data = (
            serialize_landmarks(
                landmarks
            )
        )

        return jsonify({

            **status,

            "success": True,

            "detected": True,

            "prediction":
                status["prediction"],

            "ai_prediction":
                prediction,

            "confidence":
                confidence,

            "landmarks":
                landmark_data,

            "coordinates":
                landmark_data
        })

    except Exception as e:

        print(
            "Frame API error:",
            e
        )

        return jsonify({
            "success": False,
            "message": str(e)
        }), 500


# ============================================================
# SAVE FINAL RESULT
# ============================================================

@app.route(
    "/api/exercise-result",
    methods=["POST"]
)
def api_exercise_result():

    data = request.get_json(
        silent=True
    ) or {}

    patient_id = data.get(
        "patient_id"
    ) or session.get(
        "patient_id"
    )

    exercise = data.get(
        "exercise"
    ) or session.get(
        "exercise"
    )

    session_id = data.get(
        "session_id"
    ) or session.get(
        "active_session_id"
    )

    analyzer = get_active_analyzer()

    if analyzer is not None:

        summary = analyzer.get_summary()

        repetitions = int(
            summary["repetitions"]
        )

        correct_repetitions = int(
            summary[
                "correct_repetitions"
            ]
        )

        incorrect_repetitions = int(
            summary[
                "incorrect_repetitions"
            ]
        )

        performance_score = float(
            summary[
                "performance_score"
            ]
        )

        duration_seconds = int(
            summary[
                "duration_seconds"
            ]
        )

        joint_angle = float(
            analyzer.current_angle
        )

        prediction = (
            analyzer.last_prediction_text
        )

        feedback = (
            analyzer.last_feedback
        )

        analyzer_key = get_analyzer_key()

        confidence = float(
            LAST_CONFIDENCE.get(
                analyzer_key,
                0.0
            )
        )

    else:

        repetitions = int(
            data.get(
                "repetitions",
                0
            )
        )

        correct_repetitions = int(
            data.get(
                "correct_repetitions",
                0
            )
        )

        incorrect_repetitions = int(
            data.get(
                "incorrect_repetitions",
                0
            )
        )

        performance_score = float(
            data.get(
                "performance_score",
                0
            )
        )

        duration_seconds = int(
            data.get(
                "duration_seconds",
                0
            )
        )

        joint_angle = float(
            data.get(
                "joint_angle",
                0
            )
        )

        prediction = data.get(
            "prediction",
            "UNKNOWN"
        )

        confidence = float(
            data.get(
                "confidence",
                0
            )
        )

        feedback = data.get(
            "feedback",
            ""
        )

    if not patient_id or not exercise:

        return jsonify({
            "success": False,
            "message":
                "Patient and exercise are required."
        }), 400

    timestamp = datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    conn = get_db_connection()

    # --------------------------------------------------------
    # Create session if missing
    # --------------------------------------------------------

    if not session_id:

        cursor = conn.execute("""
            INSERT INTO sessions
            (
                patient_id,
                exercise,
                start_time
            )
            VALUES (?, ?, ?)
        """, (
            patient_id,
            exercise,
            timestamp
        ))

        session_id = cursor.lastrowid

    # --------------------------------------------------------
    # Insert result
    # --------------------------------------------------------

    cursor = conn.execute("""
        INSERT INTO exercise_results
        (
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
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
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
        timestamp
    ))

    result_id = cursor.lastrowid

    # --------------------------------------------------------
    # End session
    # --------------------------------------------------------

    conn.execute("""
        UPDATE sessions
        SET end_time = ?
        WHERE session_id = ?
    """, (
        timestamp,
        session_id
    ))

    conn.commit()
    conn.close()

    # --------------------------------------------------------
    # Cleanup
    # --------------------------------------------------------

    remove_analyzer()

    session.pop(
        "active_session_id",
        None
    )

    return jsonify({

        "success": True,

        "session_id":
            session_id,

        "result_id":
            result_id,

        "repetitions":
            repetitions,

        "correct_repetitions":
            correct_repetitions,

        "incorrect_repetitions":
            incorrect_repetitions,

        "performance_score":
            performance_score,

        "confidence":
            confidence,

        "joint_angle":
            joint_angle,

        "duration_seconds":
            duration_seconds
    })


# ============================================================
# PROGRESS
# ============================================================

@app.route("/progress")
def progress():

    patients = get_all_patients()

    selected_patient = request.args.get(
        "patient_id"
    )

    results = []

    summary = {
        "total_sessions": 0,
        "total_repetitions": 0,
        "correct_repetitions": 0,
        "average_performance": 0
    }

    if selected_patient:

        conn = get_db_connection()

        results = conn.execute("""
            SELECT *
            FROM exercise_results
            WHERE patient_id = ?
            ORDER BY result_id DESC
        """, (
            selected_patient,
        )).fetchall()

        row = conn.execute("""
            SELECT
                COUNT(*) AS total_sessions,
                COALESCE(
                    SUM(repetitions),
                    0
                ) AS total_repetitions,
                COALESCE(
                    SUM(correct_repetitions),
                    0
                ) AS correct_repetitions,
                COALESCE(
                    AVG(performance_score),
                    0
                ) AS average_performance
            FROM exercise_results
            WHERE patient_id = ?
        """, (
            selected_patient,
        )).fetchone()

        if row:

            summary = {
                "total_sessions":
                    row["total_sessions"],

                "total_repetitions":
                    row["total_repetitions"],

                "correct_repetitions":
                    row["correct_repetitions"],

                "average_performance":
                    round(
                        row[
                            "average_performance"
                        ] or 0,
                        1
                    )
            }

        conn.close()

    return render_template(
        "progress.html",
        patients=patients,
        selected_patient=
            selected_patient,
        results=results,
        summary=summary,
        patient_summary=summary
    )


# ============================================================
# PROGRESS API
# ============================================================

@app.route(
    "/api/progress/<patient_id>"
)
def api_progress(
    patient_id
):

    conn = get_db_connection()

    rows = conn.execute("""
        SELECT *
        FROM exercise_results
        WHERE patient_id = ?
        ORDER BY result_id DESC
    """, (
        patient_id,
    )).fetchall()

    conn.close()

    return jsonify([
        dict(row)
        for row in rows
    ])


# ============================================================
# RECENT ACTIVITY
# ============================================================

@app.route(
    "/api/recent-activity"
)
def api_recent_activity():

    return jsonify([
        dict(row)
        for row in get_recent_results()
    ])


# ============================================================
# SYSTEM STATUS
# ============================================================

@app.route(
    "/api/system-status"
)
def api_system_status():

    return jsonify({

        "database":
            os.path.exists(
                DATABASE_FILE
            ),

        "ai_model":
            AI_MODEL is not None,

        "pose_model":
            POSE_LANDMARKER is not None,

        "mediapipe":
            MEDIAPIPE_AVAILABLE,

        "movement_analyzer":
            True
    })


# ============================================================
# PATIENT API
# ============================================================

@app.route(
    "/api/patient/<patient_id>"
)
def api_patient(
    patient_id
):

    patient = get_patient(
        patient_id
    )

    if not patient:

        return jsonify({
            "success": False,
            "message":
                "Patient not found."
        }), 404

    return jsonify({
        "success": True,
        "patient":
            dict(patient)
    })


# ============================================================
# DELETE RESULT
# ============================================================

@app.route(
    "/api/result/delete/<int:result_id>",
    methods=["DELETE"]
)
def delete_result(
    result_id
):

    conn = get_db_connection()

    conn.execute("""
        DELETE FROM exercise_results
        WHERE result_id = ?
    """, (
        result_id,
    ))

    conn.commit()
    conn.close()

    return jsonify({
        "success": True
    })


# ============================================================
# CLEAR SESSION
# ============================================================

@app.route(
    "/clear-session"
)
def clear_session():

    remove_analyzer()

    session.clear()

    return redirect(
        url_for("dashboard")
    )


# ============================================================
# HEALTH
# ============================================================

@app.route("/health")
def health():

    return jsonify({

        "status":
            "running",

        "database":
            os.path.exists(
                DATABASE_FILE
            ),

        "ai_model":
            AI_MODEL is not None,

        "pose_model":
            POSE_LANDMARKER is not None,

        "movement_analyzer":
            True
    })

# ============================================================
# CONNECTION TEST
# ============================================================

@app.route("/test")
def test_connection():
    return jsonify({
        "success": True,
        "message": "Flask is working correctly."
    })
# ============================================================
# ERROR HANDLERS
# ============================================================

@app.errorhandler(404)
def page_not_found(error):

    return """
    <h2>Page Not Found</h2>
    <p>The requested page does not exist.</p>
    """, 404


@app.errorhandler(500)
def internal_error(error):

    return """
    <h2>Internal Server Error</h2>
    <p>Please check the Flask terminal for the error.</p>
    """, 500


# ============================================================
# START APPLICATION
# ============================================================
# ============================================================
# START APPLICATION
# ============================================================

if __name__ == "__main__":

    print("\n" + "=" * 55)
    print("AI POWERED INTELLIGENT PHYSIOTHERAPY")
    print("REHABILITATION SYSTEM")
    print("=" * 55)

    # Initialize database
    print("\nInitializing database...")

    try:
        initialize_database()
        print("Database initialized successfully.")
    except Exception as e:
        print("Database initialization error:", e)
        raise

    # Load Random Forest model
    print("\nLoading AI model...")

    ai_loaded = load_ai_model()

    # Load MediaPipe pose model
    print("\nLoading MediaPipe pose model...")

    pose_loaded = load_pose_model()

    # Display system status
    print("\n" + "=" * 55)
    print("SYSTEM STATUS")
    print("=" * 55)

    print("Database:", "Available")
    print(
        "Random Forest:",
        "Available" if ai_loaded else "Not Available"
    )
    print(
        "MediaPipe:",
        "Available" if pose_loaded else "Not Available"
    )

    print("\nStarting Flask server...")
    print("Dashboard: http://127.0.0.1:5002")
    print("Connection test: http://127.0.0.1:5002/test")
    print("Health check: http://127.0.0.1:5002/health")
    print("=" * 55)

    # Start Flask server
    app.run(
        host="127.0.0.1",
        port=5002,
        debug=False,
        use_reloader=False,
        threaded=True
    )