import os
import cv2
import numpy as np
import pandas as pd
import mediapipe as mp

# ============================================================
# PATHS
# ============================================================

DATASET_PATH = os.path.join("Dataset", "BLURRED")
MODEL_PATH = "pose_landmarker_full.task"
OUTPUT_FILE = "physiotherapy_features.csv"

EXERCISES = [
    "Arm Raise Correct",
    "Arm Raise Incorrect",
    "Knee Extension Correct",
    "Knee Extension Incorrect",
    "Sit To Stand Correct",
    "Sit To Stand Incorrect"
]

# ============================================================
# MEDIAPIPE
# ============================================================

BaseOptions = mp.tasks.BaseOptions
PoseLandmarker = mp.tasks.vision.PoseLandmarker
PoseLandmarkerOptions = mp.tasks.vision.PoseLandmarkerOptions
RunningMode = mp.tasks.vision.RunningMode

options = PoseLandmarkerOptions(
    base_options=BaseOptions(model_asset_path=MODEL_PATH),
    running_mode=RunningMode.IMAGE,
    num_poses=1,
    min_pose_detection_confidence=0.5,
    min_pose_presence_confidence=0.5,
    min_tracking_confidence=0.5
)

# ============================================================
# LANDMARK INDICES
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
# ANGLE FUNCTION
# ============================================================

def calculate_angle(a, b, c):

    a = np.array(a)
    b = np.array(b)
    c = np.array(c)

    ba = a - b
    bc = c - b

    denominator = np.linalg.norm(ba) * np.linalg.norm(bc)

    if denominator == 0:
        return 0.0

    cosine_angle = np.dot(ba, bc) / denominator

    cosine_angle = np.clip(cosine_angle, -1.0, 1.0)

    angle = np.degrees(np.arccos(cosine_angle))

    return float(angle)


# ============================================================
# EXTRACT LANDMARK FEATURES
# ============================================================

def extract_features_from_pose(landmarks):

    def point(index):

        return [
            landmarks[index].x,
            landmarks[index].y
        ]

    features = {}

    # --------------------------------------------------------
    # BODY LANDMARKS
    # --------------------------------------------------------

    selected_landmarks = {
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

    for name, index in selected_landmarks.items():

        features[name + "_x"] = landmarks[index].x
        features[name + "_y"] = landmarks[index].y

    # --------------------------------------------------------
    # JOINT ANGLES
    # --------------------------------------------------------

    features["left_elbow_angle"] = calculate_angle(
        point(LEFT_SHOULDER),
        point(LEFT_ELBOW),
        point(LEFT_WRIST)
    )

    features["right_elbow_angle"] = calculate_angle(
        point(RIGHT_SHOULDER),
        point(RIGHT_ELBOW),
        point(RIGHT_WRIST)
    )

    features["left_knee_angle"] = calculate_angle(
        point(LEFT_HIP),
        point(LEFT_KNEE),
        point(LEFT_ANKLE)
    )

    features["right_knee_angle"] = calculate_angle(
        point(RIGHT_HIP),
        point(RIGHT_KNEE),
        point(RIGHT_ANKLE)
    )

    features["left_hip_angle"] = calculate_angle(
        point(LEFT_SHOULDER),
        point(LEFT_HIP),
        point(LEFT_KNEE)
    )

    features["right_hip_angle"] = calculate_angle(
        point(RIGHT_SHOULDER),
        point(RIGHT_HIP),
        point(RIGHT_KNEE)
    )

    # --------------------------------------------------------
    # VERTICAL POSITIONS
    # --------------------------------------------------------

    features["left_shoulder_y"] = landmarks[LEFT_SHOULDER].y
    features["right_shoulder_y"] = landmarks[RIGHT_SHOULDER].y

    features["left_wrist_y"] = landmarks[LEFT_WRIST].y
    features["right_wrist_y"] = landmarks[RIGHT_WRIST].y

    features["left_hip_y"] = landmarks[LEFT_HIP].y
    features["right_hip_y"] = landmarks[RIGHT_HIP].y

    features["left_knee_y"] = landmarks[LEFT_KNEE].y
    features["right_knee_y"] = landmarks[RIGHT_KNEE].y

    features["left_ankle_y"] = landmarks[LEFT_ANKLE].y
    features["right_ankle_y"] = landmarks[RIGHT_ANKLE].y

    return features


# ============================================================
# MAIN
# ============================================================

def main():

    print("\n==============================================")
    print("AI PHYSIOTHERAPY FEATURE EXTRACTION")
    print("==============================================\n")

    if not os.path.exists(DATASET_PATH):

        print("ERROR: Dataset folder not found:")
        print(DATASET_PATH)
        return

    if not os.path.exists(MODEL_PATH):

        print("ERROR: MediaPipe model not found:")
        print(MODEL_PATH)
        return

    all_rows = []

    total_videos = 0
    successful_videos = 0

    print("Loading MediaPipe Pose Landmarker...\n")

    # --------------------------------------------------------
    # IMAGE MODE
    # --------------------------------------------------------

    with PoseLandmarker.create_from_options(options) as landmarker:

        for exercise_folder in EXERCISES:

            folder_path = os.path.join(
                DATASET_PATH,
                exercise_folder
            )

            if not os.path.exists(folder_path):

                print("Folder not found:", folder_path)
                continue

            # ------------------------------------------------
            # LABEL
            # ------------------------------------------------

            if "Correct" in exercise_folder:
                label = "Correct"
            else:
                label = "Incorrect"

            exercise_name = exercise_folder.replace(
                " Correct", ""
            ).replace(
                " Incorrect", ""
            )

            video_files = [
                f for f in os.listdir(folder_path)
                if f.lower().endswith(
                    (".mp4", ".avi", ".mov", ".mkv")
                )
            ]

            print("\n----------------------------------------------")
            print(exercise_folder)
            print("Videos:", len(video_files))
            print("----------------------------------------------")

            for video_file in video_files:

                total_videos += 1

                video_path = os.path.join(
                    folder_path,
                    video_file
                )

                print(
                    f"Processing {total_videos}: {video_file}"
                )

                cap = cv2.VideoCapture(video_path)

                if not cap.isOpened():

                    print("  ERROR: Cannot open video")
                    continue

                frame_number = 0
                video_rows = []

                while True:

                    ret, frame = cap.read()

                    if not ret:
                        break

                    frame_number += 1

                    # ----------------------------------------
                    # Convert OpenCV BGR -> RGB
                    # ----------------------------------------

                    try:

                        rgb_frame = cv2.cvtColor(
                            frame,
                            cv2.COLOR_BGR2RGB
                        )

                        mp_image = mp.Image(
                            image_format=mp.ImageFormat.SRGB,
                            data=rgb_frame
                        )

                        # ------------------------------------
                        # IMAGE MODE
                        # NO TIMESTAMP
                        # ------------------------------------

                        result = landmarker.detect(mp_image)

                    except Exception as e:

                        print(
                            f"  Frame {frame_number} error: {e}"
                        )

                        continue

                    # ----------------------------------------
                    # Check pose
                    # ----------------------------------------

                    if not result.pose_landmarks:

                        continue

                    landmarks = result.pose_landmarks[0]

                    # ----------------------------------------
                    # Extract features
                    # ----------------------------------------

                    try:

                        features = extract_features_from_pose(
                            landmarks
                        )

                    except Exception as e:

                        print(
                            f"  Feature error frame "
                            f"{frame_number}: {e}"
                        )

                        continue

                    # ----------------------------------------
                    # Metadata
                    # ----------------------------------------

                    features["exercise"] = exercise_name
                    features["label"] = label
                    features["video"] = video_file
                    features["frame"] = frame_number

                    video_rows.append(features)

                cap.release()

                # --------------------------------------------
                # Save video data
                # --------------------------------------------

                if len(video_rows) > 0:

                    successful_videos += 1
                    all_rows.extend(video_rows)

                    print(
                        f"  Pose frames: {len(video_rows)}"
                    )

                else:

                    print(
                        "  WARNING: No pose detected"
                    )

    # ========================================================
    # SAVE CSV
    # ========================================================

    print("\n==============================================")
    print("EXTRACTION COMPLETED")
    print("==============================================")

    print(
        "\nTotal videos found:",
        total_videos
    )

    print(
        "Videos with pose data:",
        successful_videos
    )

    print(
        "Total feature rows:",
        len(all_rows)
    )

    if len(all_rows) == 0:

        print("\nERROR: No features were extracted.")
        print("Please check the dataset videos.")
        return

    df = pd.DataFrame(all_rows)

    df.to_csv(
        OUTPUT_FILE,
        index=False
    )

    print(
        "\nCSV saved successfully:"
    )

    print(
        os.path.abspath(OUTPUT_FILE)
    )

    print("\nExercise distribution:")

    print(
        df["exercise"].value_counts()
    )

    print("\nLabel distribution:")

    print(
        df["label"].value_counts()
    )

    print("\nFirst 5 rows:")

    print(
        df.head()
    )

    print("\n==============================================")
    print("DONE")
    print("==============================================")


if __name__ == "__main__":
    main()