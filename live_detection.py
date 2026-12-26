# ============================================================
# AI POWERED INTELLIGENT PHYSIOTHERAPY REHABILITATION SYSTEM
# live_detection.py
# ============================================================

import os
import time
import cv2
import joblib
import numpy as np
import mediapipe as mp

from movement_analysis import MovementAnalyzer
from progress_monitoring import save_exercise_result


# ============================================================
# FILE PATHS
# ============================================================

MODEL_FILE = "physiotherapy_model.pkl"
POSE_MODEL = "pose_landmarker_full.task"


# ============================================================
# SETTINGS
# ============================================================

WINDOW_SIZE = 60
PREDICTION_INTERVAL = 1.0


# ============================================================
# MEDIAPIPE LANDMARK INDICES
# ============================================================

NOSE = 0

LEFT_SHOULDER = 11
RIGHT_SHOULDER = 12

LEFT_ELBOW = 13
RIGHT_ELBOW = 14

LEFT_WRIST = 15
RIGHT_WRIST = 16

LEFT_HIP = 23
RIGHT_HIP = 24

LEFT_KNEE = 25
RIGHT_KNEE = 26

LEFT_ANKLE = 27
RIGHT_ANKLE = 28


# ============================================================
# CHECK REQUIRED FILES
# ============================================================

def check_files():

    missing_files = []

    if not os.path.exists(MODEL_FILE):
        missing_files.append(MODEL_FILE)

    if not os.path.exists(POSE_MODEL):
        missing_files.append(POSE_MODEL)

    if missing_files:

        print("\nMissing required files:")

        for file in missing_files:
            print(" -", file)

        return False

    return True


# ============================================================
# LOAD TRAINED MODEL
# ============================================================

def load_model():

    print("\nLoading physiotherapy model...")

    loaded = joblib.load(MODEL_FILE)

    model = loaded
    feature_columns = None

    # --------------------------------------------------------
    # If model was saved as dictionary
    # --------------------------------------------------------

    if isinstance(loaded, dict):

        if "model" in loaded:
            model = loaded["model"]

        if "features" in loaded:
            feature_columns = loaded["features"]

        elif "feature_columns" in loaded:
            feature_columns = loaded["feature_columns"]

    # --------------------------------------------------------
    # Try sklearn feature names
    # --------------------------------------------------------

    if feature_columns is None:

        if hasattr(model, "feature_names_in_"):

            feature_columns = list(
                model.feature_names_in_
            )

    if feature_columns is None:

        print("Warning: Model feature names not found.")

    else:

        feature_columns = list(feature_columns)

        print(
            "Model features:",
            len(feature_columns)
        )

    print("Model loaded successfully.")

    return model, feature_columns


# ============================================================
# CREATE MEDIAPIPE POSE LANDMARKER
# ============================================================

def create_landmarker():

    BaseOptions = mp.tasks.BaseOptions

    PoseLandmarker = mp.tasks.vision.PoseLandmarker

    PoseLandmarkerOptions = (
        mp.tasks.vision.PoseLandmarkerOptions
    )

    VisionRunningMode = (
        mp.tasks.vision.RunningMode
    )

    options = PoseLandmarkerOptions(

        base_options=BaseOptions(
            model_asset_path=POSE_MODEL
        ),

        running_mode=VisionRunningMode.IMAGE,

        num_poses=1,

        min_pose_detection_confidence=0.5,

        min_pose_presence_confidence=0.5,

        min_tracking_confidence=0.5
    )

    return PoseLandmarker.create_from_options(
        options
    )


# ============================================================
# EXTRACT FRAME FEATURES
# ============================================================

def extract_frame_features(landmarks):

    features = {}

    if landmarks is None:
        return features

    # --------------------------------------------------------
    # All landmarks
    # --------------------------------------------------------

    for i, landmark in enumerate(landmarks):

        features[f"x_{i}"] = float(
            landmark.x
        )

        features[f"y_{i}"] = float(
            landmark.y
        )

        features[f"z_{i}"] = float(
            landmark.z
        )

        features[f"visibility_{i}"] = float(
            landmark.visibility
        )

    # --------------------------------------------------------
    # Important joint coordinates
    # --------------------------------------------------------

    important_points = {

        "nose": NOSE,

        "left_shoulder": LEFT_SHOULDER,
        "right_shoulder": RIGHT_SHOULDER,

        "left_elbow": LEFT_ELBOW,
        "right_elbow": RIGHT_ELBOW,

        "left_wrist": LEFT_WRIST,
        "right_wrist": RIGHT_WRIST,

        "left_hip": LEFT_HIP,
        "right_hip": RIGHT_HIP,

        "left_knee": LEFT_KNEE,
        "right_knee": RIGHT_KNEE,

        "left_ankle": LEFT_ANKLE,
        "right_ankle": RIGHT_ANKLE
    }

    for name, index in important_points.items():

        point = landmarks[index]

        features[f"{name}_x"] = float(
            point.x
        )

        features[f"{name}_y"] = float(
            point.y
        )

        features[f"{name}_z"] = float(
            point.z
        )

    return features


# ============================================================
# AGGREGATE FEATURES
# ============================================================

def aggregate_features(frame_features):

    if not frame_features:
        return {}

    all_keys = set()

    for frame in frame_features:

        all_keys.update(
            frame.keys()
        )

    result = {}

    for key in sorted(all_keys):

        values = []

        for frame in frame_features:

            if key in frame:

                value = frame[key]

                if np.isfinite(value):

                    values.append(value)

        if not values:
            continue

        values = np.array(
            values,
            dtype=float
        )

        result[f"{key}_mean"] = float(
            np.mean(values)
        )

        result[f"{key}_std"] = float(
            np.std(values)
        )

        result[f"{key}_min"] = float(
            np.min(values)
        )

        result[f"{key}_max"] = float(
            np.max(values)
        )

    return result


# ============================================================
# PREPARE MODEL INPUT
# ============================================================

def prepare_model_input(
    frame_features,
    feature_columns
):

    aggregated = aggregate_features(
        frame_features
    )

    # --------------------------------------------------------
    # Model feature names available
    # --------------------------------------------------------

    if feature_columns:

        row = []

        for column in feature_columns:

            value = aggregated.get(
                column,
                0.0
            )

            row.append(value)

        return np.array(
            [row],
            dtype=float
        )

    # --------------------------------------------------------
    # Fallback
    # --------------------------------------------------------

    values = list(
        aggregated.values()
    )

    if not values:
        return None

    values = values[:132]

    while len(values) < 132:

        values.append(0.0)

    return np.array(
        [values],
        dtype=float
    )


# ============================================================
# INTERPRET AI PREDICTION
# ============================================================

def interpret_prediction(prediction):

    if prediction is None:
        return "WAITING"

    text = str(
        prediction
    ).strip().upper()

    # IMPORTANT:
    # Check INCORRECT before CORRECT because
    # "INCORRECT" contains the word "CORRECT".

    if any(
        word in text
        for word in [
            "INCORRECT",
            "WRONG",
            "IMPROPER",
            "BAD",
            "ERROR"
        ]
    ):

        return "INCORRECT"

    if any(
        word in text
        for word in [
            "CORRECT",
            "GOOD",
            "PROPER",
            "NORMAL"
        ]
    ):

        return "CORRECT"

    # --------------------------------------------------------
    # Numeric prediction
    # --------------------------------------------------------

    try:

        value = int(
            float(text)
        )

        if value == 1:
            return "CORRECT"

        if value == 0:
            return "INCORRECT"

    except Exception:
        pass

    return "WAITING"


# ============================================================
# DRAW POSE
# ============================================================

def draw_pose(
    frame,
    landmarks
):

    if landmarks is None:
        return frame

    h, w, _ = frame.shape

    connections = [

        (LEFT_SHOULDER, RIGHT_SHOULDER),

        (LEFT_SHOULDER, LEFT_ELBOW),
        (LEFT_ELBOW, LEFT_WRIST),

        (RIGHT_SHOULDER, RIGHT_ELBOW),
        (RIGHT_ELBOW, RIGHT_WRIST),

        (LEFT_SHOULDER, LEFT_HIP),
        (RIGHT_SHOULDER, RIGHT_HIP),

        (LEFT_HIP, RIGHT_HIP),

        (LEFT_HIP, LEFT_KNEE),
        (LEFT_KNEE, LEFT_ANKLE),

        (RIGHT_HIP, RIGHT_KNEE),
        (RIGHT_KNEE, RIGHT_ANKLE)
    ]

    # --------------------------------------------------------
    # Draw connections
    # --------------------------------------------------------

    for start, end in connections:

        x1 = int(
            landmarks[start].x * w
        )

        y1 = int(
            landmarks[start].y * h
        )

        x2 = int(
            landmarks[end].x * w
        )

        y2 = int(
            landmarks[end].y * h
        )

        cv2.line(
            frame,
            (x1, y1),
            (x2, y2),
            (255, 255, 255),
            2
        )

    # --------------------------------------------------------
    # Draw landmarks
    # --------------------------------------------------------

    for landmark in landmarks:

        x = int(
            landmark.x * w
        )

        y = int(
            landmark.y * h
        )

        cv2.circle(
            frame,
            (x, y),
            4,
            (0, 255, 0),
            -1
        )

    return frame


# ============================================================
# DISPLAY TEXT
# ============================================================

def draw_text(
    frame,
    text,
    position,
    scale=0.7,
    thickness=2
):

    cv2.putText(
        frame,
        str(text),
        position,
        cv2.FONT_HERSHEY_SIMPLEX,
        scale,
        (255, 255, 255),
        thickness,
        cv2.LINE_AA
    )


# ============================================================
# MAIN LIVE DETECTION FUNCTION
# ============================================================

def start_detection(
    patient_id,
    exercise
):

    print("\n" + "=" * 60)
    print("AI PHYSIOTHERAPY LIVE DETECTION")
    print("=" * 60)

    print("Patient ID :", patient_id)
    print("Exercise   :", exercise)

    # --------------------------------------------------------
    # Check files
    # --------------------------------------------------------

    if not check_files():

        print("\nRequired files are missing.")

        return None

    # --------------------------------------------------------
    # Load AI model
    # --------------------------------------------------------

    try:

        model, feature_columns = load_model()

    except Exception as e:

        print(
            "\nError loading AI model:",
            e
        )

        return None

    # --------------------------------------------------------
    # Create pose detector
    # --------------------------------------------------------

    try:

        landmarker = create_landmarker()

    except Exception as e:

        print(
            "\nError loading MediaPipe:",
            e
        )

        return None

    # --------------------------------------------------------
    # Create movement analyzer
    # --------------------------------------------------------

    analyzer = MovementAnalyzer(
        exercise
    )

    # --------------------------------------------------------
    # Open webcam
    # --------------------------------------------------------

    cap = cv2.VideoCapture(0)

    if not cap.isOpened():

        print(
            "\nUnable to open webcam."
        )

        landmarker.close()

        return None

    # --------------------------------------------------------
    # Webcam resolution
    # --------------------------------------------------------

    cap.set(
        cv2.CAP_PROP_FRAME_WIDTH,
        1280
    )

    cap.set(
        cv2.CAP_PROP_FRAME_HEIGHT,
        720
    )

    # --------------------------------------------------------
    # Prediction variables
    # --------------------------------------------------------

    frame_buffer = []

    last_prediction_time = 0

    last_prediction = None

    prediction_confidence = 0.0

    # --------------------------------------------------------
    # Session
    # --------------------------------------------------------

    session_start = time.time()

    print("\nLive detection started.")
    print("Press Q to exit.")
    print("Press R to reset.")

    # ========================================================
    # CAMERA LOOP
    # ========================================================

    try:

        while True:

            ret, frame = cap.read()

            if not ret:

                print(
                    "\nUnable to read webcam frame."
                )

                break

            # ------------------------------------------------
            # Flip camera
            # ------------------------------------------------

            frame = cv2.flip(
                frame,
                1
            )

            # ------------------------------------------------
            # Convert BGR -> RGB
            # ------------------------------------------------

            rgb_frame = cv2.cvtColor(
                frame,
                cv2.COLOR_BGR2RGB
            )

            # ------------------------------------------------
            # MediaPipe image
            # ------------------------------------------------

            mp_image = mp.Image(
                image_format=mp.ImageFormat.SRGB,
                data=rgb_frame
            )

            # ------------------------------------------------
            # Detect pose
            # ------------------------------------------------

            detection_result = (
                landmarker.detect(
                    mp_image
                )
            )

            landmarks = None

            if detection_result.pose_landmarks:

                landmarks = (
                    detection_result.pose_landmarks[0]
                )

            # ------------------------------------------------
            # Draw pose
            # ------------------------------------------------

            frame = draw_pose(
                frame,
                landmarks
            )

            # ------------------------------------------------
            # AI feature extraction
            # ------------------------------------------------

            if landmarks is not None:

                frame_features = (
                    extract_frame_features(
                        landmarks
                    )
                )

                frame_buffer.append(
                    frame_features
                )

                if len(frame_buffer) > WINDOW_SIZE:

                    frame_buffer.pop(0)

            # ------------------------------------------------
            # AI prediction
            # ------------------------------------------------

            current_time = time.time()

            if (
                len(frame_buffer) >= 10
                and
                current_time - last_prediction_time
                >= PREDICTION_INTERVAL
            ):

                try:

                    model_input = (
                        prepare_model_input(
                            frame_buffer,
                            feature_columns
                        )
                    )

                    if model_input is not None:

                        prediction = model.predict(
                            model_input
                        )[0]

                        last_prediction = prediction

                        # ------------------------------------
                        # Probability
                        # ------------------------------------

                        if hasattr(
                            model,
                            "predict_proba"
                        ):

                            probabilities = (
                                model.predict_proba(
                                    model_input
                                )[0]
                            )

                            prediction_confidence = (
                                float(
                                    np.max(
                                        probabilities
                                    )
                                ) * 100
                            )

                        else:

                            prediction_confidence = 0.0

                        last_prediction_time = (
                            current_time
                        )

                except Exception as e:

                    last_prediction = None

                    print(
                        "\nPrediction error:",
                        e
                    )

            # ------------------------------------------------
            # Movement analysis
            # ------------------------------------------------

            status = analyzer.update(
                landmarks,
                last_prediction
            )

            # ------------------------------------------------
            # Display values
            # ------------------------------------------------

            exercise_name = status[
                "exercise"
            ]

            repetitions = status[
                "repetitions"
            ]

            correct_reps = status[
                "correct_repetitions"
            ]

            incorrect_reps = status[
                "incorrect_repetitions"
            ]

            score = status[
                "performance_score"
            ]

            angle = status[
                "current_angle"
            ]

            movement_state = status[
                "state"
            ]

            feedback = status[
                "feedback"
            ]

            prediction_text = interpret_prediction(
                last_prediction
            )

            duration = status[
                "duration_seconds"
            ]

            # ------------------------------------------------
            # Background information
            # ------------------------------------------------

            cv2.rectangle(
                frame,
                (10, 10),
                (500, 245),
                (0, 0, 0),
                -1
            )

            # ------------------------------------------------
            # Title
            # ------------------------------------------------

            draw_text(
                frame,
                "AI PHYSIOTHERAPY ASSISTANT",
                (25, 40),
                0.75,
                2
            )

            # ------------------------------------------------
            # Patient
            # ------------------------------------------------

            draw_text(
                frame,
                f"Patient: {patient_id}",
                (25, 70)
            )

            # ------------------------------------------------
            # Exercise
            # ------------------------------------------------

            draw_text(
                frame,
                f"Exercise: {exercise_name}",
                (25, 100)
            )

            # ------------------------------------------------
            # Repetitions
            # ------------------------------------------------

            draw_text(
                frame,
                f"Repetitions: {repetitions}",
                (25, 130)
            )

            # ------------------------------------------------
            # Correct / Incorrect
            # ------------------------------------------------

            draw_text(
                frame,
                f"Correct: {correct_reps}",
                (25, 160)
            )

            draw_text(
                frame,
                f"Incorrect: {incorrect_reps}",
                (220, 160)
            )

            # ------------------------------------------------
            # Score
            # ------------------------------------------------

            draw_text(
                frame,
                f"Performance: {score}%",
                (25, 190)
            )

            # ------------------------------------------------
            # Angle
            # ------------------------------------------------

            draw_text(
                frame,
                f"Joint Angle: {angle} deg",
                (250, 190)
            )

            # ------------------------------------------------
            # State
            # ------------------------------------------------

            draw_text(
                frame,
                f"Movement: {movement_state}",
                (25, 220)
            )

            # ------------------------------------------------
            # Prediction panel
            # ------------------------------------------------

            cv2.rectangle(
                frame,
                (10, 260),
                (650, 350),
                (0, 0, 0),
                -1
            )

            draw_text(
                frame,
                f"AI Evaluation: {prediction_text}",
                (25, 295),
                0.8,
                2
            )

            if prediction_confidence > 0:

                draw_text(
                    frame,
                    f"Confidence: {prediction_confidence:.1f}%",
                    (25, 325),
                    0.65,
                    2
                )

            # ------------------------------------------------
            # Feedback panel
            # ------------------------------------------------

            cv2.rectangle(
                frame,
                (10, 365),
                (850, 440),
                (0, 0, 0),
                -1
            )

            draw_text(
                frame,
                "Feedback:",
                (25, 395),
                0.7,
                2
            )

            draw_text(
                frame,
                feedback[:85],
                (25, 425),
                0.6,
                2
            )

            # ------------------------------------------------
            # Session information
            # ------------------------------------------------

            draw_text(
                frame,
                f"Session Time: {duration}s",
                (900, 40),
                0.65,
                2
            )

            draw_text(
                frame,
                "R = Reset",
                (900, 70),
                0.65,
                2
            )

            draw_text(
                frame,
                "Q = Exit",
                (900, 100),
                0.65,
                2
            )

            # ------------------------------------------------
            # Show frame
            # ------------------------------------------------

            cv2.imshow(
                "AI Physiotherapy Live Detection",
                frame
            )

            # ------------------------------------------------
            # Keyboard
            # ------------------------------------------------

            key = cv2.waitKey(1) & 0xFF

            if key == ord("q") or key == ord("Q"):

                print(
                    "\nStopping live detection..."
                )

                break

            elif key == ord("r") or key == ord("R"):

                analyzer.reset()

                frame_buffer.clear()

                last_prediction = None

                prediction_confidence = 0.0

                last_prediction_time = 0

                session_start = time.time()

                print(
                    "\nSession reset."
                )

    except KeyboardInterrupt:

        print(
            "\nDetection interrupted."
        )

    except Exception as e:

        print(
            "\nLive detection error:",
            e
        )

    finally:

        # ----------------------------------------------------
        # Release resources
        # ----------------------------------------------------

        cap.release()

        cv2.destroyAllWindows()

        try:
            landmarker.close()
        except Exception:
            pass

        time.sleep(0.2)

        cv2.destroyAllWindows()

    # ========================================================
    # FINAL SESSION SUMMARY
    # ========================================================

    result = analyzer.get_summary()

    # --------------------------------------------------------
    # Make sure patient ID is included
    # --------------------------------------------------------

    result["patient_id"] = patient_id

    # ========================================================
    # SAVE SESSION RESULT TO DATABASE
    # ========================================================

    try:

        save_exercise_result(

            patient_id=result["patient_id"],

            exercise=result["exercise"],

            repetitions=result["repetitions"],

            correct_repetitions=result[
                "correct_repetitions"
            ],

            incorrect_repetitions=result[
                "incorrect_repetitions"
            ],

            performance_score=result[
                "performance_score"
            ],

            duration_seconds=result[
                "duration_seconds"
            ]
        )

        print(
            "\nExercise result saved successfully."
        )

    except Exception as e:

        print(
            "\nWarning: Could not save exercise result."
        )

        print(
            "Database error:",
            e
        )

    # ========================================================
    # PRINT SESSION SUMMARY
    # ========================================================

    print("\n" + "=" * 60)
    print("SESSION COMPLETED")
    print("=" * 60)

    print(
        "Patient ID:",
        result["patient_id"]
    )

    print(
        "Exercise:",
        result["exercise"]
    )

    print(
        "Repetitions:",
        result["repetitions"]
    )

    print(
        "Correct:",
        result["correct_repetitions"]
    )

    print(
        "Incorrect:",
        result["incorrect_repetitions"]
    )

    print(
        "Performance:",
        result["performance_score"],
        "%"
    )

    print(
        "Duration:",
        result["duration_seconds"],
        "seconds"
    )

    print("=" * 60)

    return result


# ============================================================
# IMPORTANT
# ============================================================
#
# There is intentionally NO terminal input here.
#
# exercise_selection.py will call:
#
# start_detection(patient_id, exercise)
#
# Run:
#
#     python exercise_selection.py
#
# ============================================================