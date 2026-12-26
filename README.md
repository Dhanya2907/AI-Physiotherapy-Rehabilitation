# AI-IPR | AI-powered physiotherapy rehabilitation

A Python semester project that uses webcam pose landmarks to track arm raises, knee extensions and sit-to-stand exercises. The movement analyzer follows joint angles over time to count repetitions and generate feedback. SQLite stores local session history.

**Status** — Academic prototype for local demonstration. Use synthetic patient profiles. Clinical performance has not been established.

## How it works

- **Offline training** — MediaPipe Pose Landmarker extracts pose information from recorded exercises. The aggregation script summarizes each video. A 300-tree Random Forest learns to classify videos as correct or incorrect.
- **Live tracking** — OpenCV captures frames. The movement analyzer tracks exercise states, repetitions and feedback.
- **Interfaces** — The Tkinter desktop client and Flask web app provide separate entry points. Run them in separate working copies to isolate their database schemas.

## Offline evaluation

The dataset contained 339 video records (174 correct and 165 incorrect). Removing the exercise, label and video columns left 129 features. A stratified split with seed 42 used 271 records for training and 68 for testing.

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
