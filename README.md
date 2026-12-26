# AI-IPR | AI-Powered Intelligent Physiotherapy Rehabilitation System

![Python](https://img.shields.io/badge/Python-3-24558a) ![MediaPipe](https://img.shields.io/badge/Pose-MediaPipe-007c83) ![OpenCV](https://img.shields.io/badge/Vision-OpenCV-4843a6) ![Flask](https://img.shields.io/badge/Web-Flask-202a44) ![SQLite](https://img.shields.io/badge/Storage-SQLite-26649b)

AI-IPR uses a webcam to track **arm raises, knee extensions and sit-to-stand movements**. It follows joint angles through each repetition, gives feedback and stores session summaries locally. A separate Random Forest experiment evaluates exercise form in recorded videos.

![Rehabilitation dashboard with sample session totals](docs/dashboard.png)

**Academic prototype** · All screenshots use fictional records. Dashboard percentages describe exercise sessions. The **92.65% offline accuracy** below measures classification on held-out videos. Clinical performance and live classification accuracy remain unverified.

[Interface](#interface) · [Architecture](#architecture) · [Offline evaluation](#offline-evaluation) · [Quick start](#quick-start)

## Interface

| 1 · Register a demo profile | 2 · Choose an exercise |
| --- | --- |
| [![Registration form](docs/patients.png)](docs/patients.png) | [![Exercise instructions](docs/exercises.png)](docs/exercises.png) |
| **3 · Review recent sessions** | **4 · Compare repetitions and session scores** |
| [![Recent activity](docs/activity.png)](docs/activity.png) | [![Progress history](docs/progress.png)](docs/progress.png) |

## Architecture

```mermaid
flowchart TD
  A[Webcam frames] --> B[MediaPipe pose landmarks]
  B --> C[Joint angles and movement states]
  C --> D[Repetition count and feedback]
  D --> E[SQLite session history]
  E --> F[Progress dashboard]
  G[Recorded videos] --> H[Pose feature extraction]
  H --> I[129 statistics per video]
  I --> J[Random Forest classifier]
  J --> K[Offline evaluation]
```

The Flask web app and Tkinter desktop client use different database schemas. Run each in its own working copy.

## Offline evaluation

A 300-tree Random Forest was trained using scikit-learn. The dataset contained 339 video records (174 correct and 165 incorrect). Removing the exercise, label and video columns left 129 features. A stratified split with seed 42 used 271 records for training and 68 for testing.

| Actual class | Predicted incorrect | Predicted correct |
| --- | ---: | ---: |
| Incorrect | 29 | 4 |
| Correct | 1 | 34 |

The classifier labelled **63 of 68 videos correctly (92.65%)**. Four incorrect movements were classified as correct. This single video-level split does not establish generalization to unseen people or accuracy on live frames.

## Quick start

From the project folder, run the angle and exercise-name tests with Python 3. No camera, dataset or external packages are needed for these tests.

```sh
python -m unittest -v test_movement
```

For the full project, use a Python environment with Tkinter. On Windows Command Prompt run

```bat
python -m venv .venv
.venv\Scripts\activate.bat
python -m pip install -r requirements.txt
```

Keep the following resources local. They are excluded from this source distribution.

1. Place a trusted MediaPipe Pose Landmarker Full model named `pose_landmarker_full.task` in the project root.
2. For training, supply an authorized `physiotherapy_video_features.csv` in the root. Alternatively, arrange authorized videos under `Dataset/BLURRED/` using the six folder names in `extract_features.py`, then run `python extract_features.py` followed by `python aggregate_features.py`.
3. Run `python train_model.py` to generate `physiotherapy_model.pkl`. Only load models you trust.
4. With a webcam connected, launch the desktop client using `python project_management.py`.

## Web interface and limitations

Run `python app.py` and visit http://127.0.0.1:5002/ to explore the five web pages. Set FLASK_SECRET_KEY for persistent sessions. Use only on localhost. Add a fictional patient to try exercise selection. Optional video setup is described in [static/videos](static/videos/README.md). Run `python -m unittest -v` after installing dependencies to check the routes and angle calculations.

The Flask prediction path currently resizes a single frame of raw landmark values to the classifier input length. Those values have different meanings from the video statistics used in training. Reuse the training feature extraction and aggregation pipeline and verify feature order before relying on web predictions. Both interfaces still need end-to-end testing.

Keep personal records, video files, feature tables, credentials and local databases out of source control.
## Future Enhancements

- Integration of Explainable AI (XAI)
- Personalized exercise recommendations
- Support for additional rehabilitation exercises
- Consistent feature extraction for training and live prediction
- Remote monitoring for physiotherapists
- Mobile application development
## Project Contribution

This project was developed as an academic team project.

### Dhanya – Lead Developer

Responsible for the complete technical implementation, including:

- System architecture and design
- Dataset preprocessing and feature extraction
- Machine learning model development and evaluation
- MediaPipe pose estimation integration
- Real-time movement analysis
- Frontend and backend development
- Database design and integration
- Testing and debugging
