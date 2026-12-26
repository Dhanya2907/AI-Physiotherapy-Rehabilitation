# ============================================================
# AI PHYSIOTHERAPY REHABILITATION SYSTEM
# movement_analysis.py
# ============================================================

import math
import time
from collections import deque


# ============================================================
# MEDIAPIPE LANDMARK INDICES
# ============================================================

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
# BASIC FUNCTIONS
# ============================================================

def get_point(landmark):
    return (
        float(landmark.x),
        float(landmark.y)
    )


def calculate_angle(a, b, c):

    try:
        ba = (
            a[0] - b[0],
            a[1] - b[1]
        )

        bc = (
            c[0] - b[0],
            c[1] - b[1]
        )

        dot = (
            ba[0] * bc[0]
            +
            ba[1] * bc[1]
        )

        mag1 = math.sqrt(
            ba[0] ** 2 +
            ba[1] ** 2
        )

        mag2 = math.sqrt(
            bc[0] ** 2 +
            bc[1] ** 2
        )

        if mag1 == 0 or mag2 == 0:
            return 0.0

        value = dot / (mag1 * mag2)

        value = max(
            -1.0,
            min(1.0, value)
        )

        angle = math.degrees(
            math.acos(value)
        )

        return angle

    except Exception:
        return 0.0


# ============================================================
# NORMALIZE EXERCISE
# ============================================================

def normalize_exercise(exercise):

    if not exercise:
        return ""

    name = str(exercise).strip().upper()

    name = name.replace("_", " ")
    name = name.replace("-", " ")

    if "ARM" in name and "RAISE" in name:
        return "ARM RAISE"

    if "KNEE" in name and "EXTENSION" in name:
        return "KNEE EXTENSION"

    if "SIT" in name and "STAND" in name:
        return "SIT TO STAND"

    return name


# ============================================================
# MOVEMENT ANALYZER
# ============================================================

class MovementAnalyzer:

    def __init__(self, exercise):

        self.exercise = normalize_exercise(
            exercise
        )

        # ----------------------------------------------------
        # COUNTERS
        # ----------------------------------------------------

        self.repetitions = 0
        self.correct_repetitions = 0
        self.incorrect_repetitions = 0

        # ----------------------------------------------------
        # STATES
        # ----------------------------------------------------

        self.state = "START"
        self.previous_state = "START"

        # ----------------------------------------------------
        # ANGLE
        # ----------------------------------------------------

        self.current_angle = 0.0

        self.minimum_angle = 180.0
        self.maximum_angle = 0.0

        self.angle_history = deque(
            maxlen=10
        )

        # ----------------------------------------------------
        # REP CONTROL
        # ----------------------------------------------------

        self.last_rep_time = 0.0

        # Smaller cooldown so repeated movements work
        self.rep_cooldown = 0.45

        # ----------------------------------------------------
        # PREDICTION
        # ----------------------------------------------------

        self.last_prediction = None

        self.last_prediction_text = "WAITING"

        self.last_feedback = (
            "Position yourself correctly."
        )

        # ----------------------------------------------------
        # VISIBILITY
        # ----------------------------------------------------

        self.landmarks_available = False

        # ----------------------------------------------------
        # SESSION
        # ----------------------------------------------------

        self.start_time = time.time()

    # ========================================================
    # RESET
    # ========================================================

    def reset(self):

        self.repetitions = 0
        self.correct_repetitions = 0
        self.incorrect_repetitions = 0

        self.state = "START"
        self.previous_state = "START"

        self.current_angle = 0.0

        self.minimum_angle = 180.0
        self.maximum_angle = 0.0

        self.angle_history.clear()

        self.last_rep_time = 0.0

        self.last_prediction = None
        self.last_prediction_text = "WAITING"

        self.last_feedback = (
            "Position yourself correctly."
        )

        self.landmarks_available = False

        self.start_time = time.time()

    # ========================================================
    # GET EXERCISE ANGLE
    # ========================================================

    def get_exercise_angle(self, landmarks):

        if landmarks is None:
            return None

        try:

            # =================================================
            # KNEE EXTENSION
            # =================================================

            if self.exercise == "KNEE EXTENSION":

                left_angle = calculate_angle(
                    get_point(
                        landmarks[LEFT_HIP]
                    ),
                    get_point(
                        landmarks[LEFT_KNEE]
                    ),
                    get_point(
                        landmarks[LEFT_ANKLE]
                    )
                )

                right_angle = calculate_angle(
                    get_point(
                        landmarks[RIGHT_HIP]
                    ),
                    get_point(
                        landmarks[RIGHT_KNEE]
                    ),
                    get_point(
                        landmarks[RIGHT_ANKLE]
                    )
                )

                return (
                    left_angle +
                    right_angle
                ) / 2

            # =================================================
            # SIT TO STAND
            # =================================================

            if self.exercise == "SIT TO STAND":

                left_angle = calculate_angle(
                    get_point(
                        landmarks[LEFT_HIP]
                    ),
                    get_point(
                        landmarks[LEFT_KNEE]
                    ),
                    get_point(
                        landmarks[LEFT_ANKLE]
                    )
                )

                right_angle = calculate_angle(
                    get_point(
                        landmarks[RIGHT_HIP]
                    ),
                    get_point(
                        landmarks[RIGHT_KNEE]
                    ),
                    get_point(
                        landmarks[RIGHT_ANKLE]
                    )
                )

                return (
                    left_angle +
                    right_angle
                ) / 2

            # =================================================
            # ARM RAISE
            #
            # Use shoulder -> wrist vertical position.
            # This is more suitable than elbow angle.
            # =================================================

            if self.exercise == "ARM RAISE":

                left_shoulder = get_point(
                    landmarks[LEFT_SHOULDER]
                )

                right_shoulder = get_point(
                    landmarks[RIGHT_SHOULDER]
                )

                left_wrist = get_point(
                    landmarks[LEFT_WRIST]
                )

                right_wrist = get_point(
                    landmarks[RIGHT_WRIST]
                )

                left_value = (
                    left_shoulder[1]
                    -
                    left_wrist[1]
                )

                right_value = (
                    right_shoulder[1]
                    -
                    right_wrist[1]
                )

                # Convert to approximate movement angle
                movement = (
                    (left_value + right_value)
                    / 2
                )

                # Map movement into 0-180 range
                angle = 90 + (
                    movement * 180
                )

                return max(
                    0,
                    min(180, angle)
                )

        except Exception as e:

            print(
                "Angle calculation error:",
                e
            )

            return None

        return None

    # ========================================================
    # DETERMINE STATE
    # ========================================================

    def determine_state(self, angle):

        if angle is None:
            return "NO MOVEMENT"

        # ====================================================
        # ARM RAISE
        # ====================================================

        if self.exercise == "ARM RAISE":

            if angle < 75:
                return "LOW"

            elif angle < 125:
                return "RAISING"

            else:
                return "RAISED"

        # ====================================================
        # KNEE EXTENSION
        # ====================================================

        if self.exercise == "KNEE EXTENSION":

            if angle < 80:
                return "BENT"

            elif angle < 145:
                return "EXTENDING"

            else:
                return "EXTENDED"

        # ====================================================
        # SIT TO STAND
        # ====================================================

        if self.exercise == "SIT TO STAND":

            if angle < 80:
                return "SITTING"

            elif angle < 145:
                return "RISING"

            else:
                return "STANDING"

        return "MOVING"

    # ========================================================
    # REP DETECTION
    # ========================================================

    def detect_repetition(self, old_state, new_state):

        now = time.time()

        # ----------------------------------------------------
        # Cooldown
        # ----------------------------------------------------

        if (
            now - self.last_rep_time
            <
            self.rep_cooldown
        ):
            return False

        # ====================================================
        # ARM RAISE
        #
        # LOW -> RAISED -> LOW
        # ====================================================

        if self.exercise == "ARM RAISE":

            if (
                old_state == "RAISED"
                and
                new_state == "LOW"
            ):

                self.last_rep_time = now

                return True

        # ====================================================
        # KNEE EXTENSION
        #
        # BENT -> EXTENDED -> BENT
        # ====================================================

        elif self.exercise == "KNEE EXTENSION":

            if (
                old_state == "EXTENDED"
                and
                new_state == "BENT"
            ):

                self.last_rep_time = now

                return True

        # ====================================================
        # SIT TO STAND
        #
        # SITTING -> STANDING -> SITTING
        # ====================================================

        elif self.exercise == "SIT TO STAND":

            if (
                old_state == "STANDING"
                and
                new_state == "SITTING"
            ):

                self.last_rep_time = now

                return True

        return False

    # ========================================================
    # PREDICTION
    # ========================================================

    def interpret_prediction(self, prediction):

        if prediction is None:
            return "WAITING"

        self.last_prediction = prediction

        text = str(
            prediction
        ).strip().upper()

        # IMPORTANT:
        # INCORRECT MUST BE CHECKED FIRST
        # Otherwise "INCORRECT" contains "CORRECT".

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

        # Numeric labels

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

    # ========================================================
    # REGISTER REP QUALITY
    # ========================================================

    def register_rep_quality(
        self,
        prediction=None
    ):

        result = self.interpret_prediction(
            prediction
        )

        if result == "CORRECT":

            self.correct_repetitions += 1

        elif result == "INCORRECT":

            self.incorrect_repetitions += 1

        return result

    # ========================================================
    # FEEDBACK
    # ========================================================

    def generate_feedback(
        self,
        state=None,
        prediction=None
    ):

        if state is None:
            state = self.state

        prediction_text = (
            self.interpret_prediction(
                prediction
            )
        )

        # ----------------------------------------------------
        # CORRECT
        # ----------------------------------------------------

        if prediction_text == "CORRECT":

            if self.exercise == "ARM RAISE":
                return (
                    "Good arm movement. "
                    "Keep your posture straight."
                )

            if self.exercise == "KNEE EXTENSION":
                return (
                    "Good knee extension. "
                    "Maintain controlled movement."
                )

            if self.exercise == "SIT TO STAND":
                return (
                    "Good movement. "
                    "Keep your back straight."
                )

            return "Good movement."

        # ----------------------------------------------------
        # INCORRECT
        # ----------------------------------------------------

        if prediction_text == "INCORRECT":

            if self.exercise == "ARM RAISE":
                return (
                    "Raise your arm correctly "
                    "and maintain proper posture."
                )

            if self.exercise == "KNEE EXTENSION":
                return (
                    "Extend your knee slowly "
                    "and maintain proper position."
                )

            if self.exercise == "SIT TO STAND":
                return (
                    "Maintain proper posture "
                    "while standing."
                )

            return "Please correct your movement."

        # ----------------------------------------------------
        # NO MOVEMENT
        # ----------------------------------------------------

        if state == "NO MOVEMENT":

            return (
                "Body not detected. "
                "Move into camera view."
            )

        # ----------------------------------------------------
        # ARM RAISE
        # ----------------------------------------------------

        if self.exercise == "ARM RAISE":

            if state == "LOW":
                return "Start raising your arms."

            if state == "RAISING":
                return "Keep raising your arms."

            if state == "RAISED":
                return (
                    "Good. Slowly lower your arms."
                )

        # ----------------------------------------------------
        # KNEE EXTENSION
        # ----------------------------------------------------

        if self.exercise == "KNEE EXTENSION":

            if state == "BENT":
                return "Start extending your knee."

            if state == "EXTENDING":
                return "Continue extending your knee."

            if state == "EXTENDED":
                return (
                    "Good. Slowly bend your knee."
                )

        # ----------------------------------------------------
        # SIT TO STAND
        # ----------------------------------------------------

        if self.exercise == "SIT TO STAND":

            if state == "SITTING":
                return "Start standing up."

            if state == "RISING":
                return "Keep rising slowly."

            if state == "STANDING":
                return (
                    "Good. Slowly sit down."
                )

        return "Continue the exercise."

    # ========================================================
    # UPDATE
    # ========================================================

    def update(
        self,
        landmarks,
        prediction=None
    ):

        self.landmarks_available = (
            landmarks is not None
        )

        # ----------------------------------------------------
        # No body
        # ----------------------------------------------------

        if landmarks is None:

            self.last_feedback = (
                "Body not detected. "
                "Move into camera view."
            )

            return self.get_status()

        # ----------------------------------------------------
        # Calculate angle
        # ----------------------------------------------------

        angle = self.get_exercise_angle(
            landmarks
        )

        if angle is None:

            self.last_feedback = (
                "Unable to analyse movement."
            )

            return self.get_status()

        self.current_angle = angle

        self.angle_history.append(
            angle
        )

        self.minimum_angle = min(
            self.minimum_angle,
            angle
        )

        self.maximum_angle = max(
            self.maximum_angle,
            angle
        )

        # ----------------------------------------------------
        # New state
        # ----------------------------------------------------

        new_state = self.determine_state(
            angle
        )

        old_state = self.state

        self.previous_state = old_state

        # ----------------------------------------------------
        # REP DETECTION
        # ----------------------------------------------------

        rep_completed = (
            self.detect_repetition(
                old_state,
                new_state
            )
        )

        # ----------------------------------------------------
        # Update state
        # ----------------------------------------------------

        self.state = new_state

        # ----------------------------------------------------
        # REP QUALITY
        # ----------------------------------------------------

        rep_quality = None

        if rep_completed:

            self.repetitions += 1

            rep_quality = (
                self.register_rep_quality(
                    prediction
                )
            )

            print(
                f"[REP {self.repetitions}] "
                f"{rep_quality}"
            )

        # ----------------------------------------------------
        # Prediction
        # ----------------------------------------------------

        if prediction is not None:

            self.last_prediction_text = (
                self.interpret_prediction(
                    prediction
                )
            )

        # ----------------------------------------------------
        # Feedback
        # ----------------------------------------------------

        self.last_feedback = (
            self.generate_feedback(
                self.state,
                prediction
            )
        )

        # ----------------------------------------------------
        # STATUS
        # ----------------------------------------------------

        status = self.get_status()

        status["rep_completed"] = (
            rep_completed
        )

        status["rep_quality"] = (
            rep_quality
        )

        return status

    # ========================================================
    # PERFORMANCE SCORE
    # ========================================================

    def get_performance_score(self):

        total = (
            self.correct_repetitions
            +
            self.incorrect_repetitions
        )

        if total <= 0:
            return 0.0

        score = (
            self.correct_repetitions
            /
            total
        ) * 100

        return round(
            score,
            2
        )

    # ========================================================
    # DURATION
    # ========================================================

    def get_duration(self):

        return int(
            time.time()
            -
            self.start_time
        )

    # ========================================================
    # STATUS
    # ========================================================

    def get_status(self):

        return {

            "exercise":
                self.exercise,

            "repetitions":
                self.repetitions,

            "correct_repetitions":
                self.correct_repetitions,

            "incorrect_repetitions":
                self.incorrect_repetitions,

            "performance_score":
                self.get_performance_score(),

            "current_angle":
                round(
                    self.current_angle,
                    2
                ),

            "minimum_angle":
                round(
                    self.minimum_angle,
                    2
                ),

            "maximum_angle":
                round(
                    self.maximum_angle,
                    2
                ),

            "state":
                self.state,

            "prediction":
                self.last_prediction_text,

            "feedback":
                self.last_feedback,

            "duration_seconds":
                self.get_duration(),

            "landmarks_available":
                self.landmarks_available
        }

    # ========================================================
    # FINAL SUMMARY
    # ========================================================

    def get_summary(self):

        return {

            "exercise":
                self.exercise,

            "repetitions":
                self.repetitions,

            "correct_repetitions":
                self.correct_repetitions,

            "incorrect_repetitions":
                self.incorrect_repetitions,

            "performance_score":
                self.get_performance_score(),

            "duration_seconds":
                self.get_duration(),

            "minimum_angle":
                round(
                    self.minimum_angle,
                    2
                ),

            "maximum_angle":
                round(
                    self.maximum_angle,
                    2
                )
        }


# ============================================================
# TEST
# ============================================================

if __name__ == "__main__":

    print("=" * 60)
    print("AI PHYSIOTHERAPY MOVEMENT ANALYSIS")
    print("=" * 60)

    analyzer = MovementAnalyzer(
        "Arm Raise"
    )

    print(
        "Exercise:",
        analyzer.exercise
    )

    print(
        "Initial status:"
    )

    print(
        analyzer.get_status()
    )

    print("=" * 60)