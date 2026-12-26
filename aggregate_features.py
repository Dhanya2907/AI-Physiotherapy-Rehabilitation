import os
import sys
import pandas as pd

# ============================================================
# FILE PATHS
# ============================================================

INPUT_FILE = "physiotherapy_features.csv"
OUTPUT_FILE = "physiotherapy_video_features.csv"

GROUP_COLUMNS = ["exercise", "label", "video"]
METADATA_COLUMNS = ["exercise", "label", "video", "frame"]

# ============================================================
# LOAD DATA
# ============================================================

print("\n==============================================")
print("VIDEO-LEVEL FEATURE AGGREGATION")
print("==============================================\n")

if not os.path.exists(INPUT_FILE):
    print("ERROR: Input file not found:")
    print(os.path.abspath(INPUT_FILE))
    sys.exit(1)

df = pd.read_csv(INPUT_FILE)

print("Input file:", INPUT_FILE)
print("Frame rows:", len(df))
print("Input columns:", len(df.columns))

# ============================================================
# VALIDATE REQUIRED COLUMNS
# ============================================================

missing_columns = [
    col for col in GROUP_COLUMNS
    if col not in df.columns
]

if missing_columns:
    print("ERROR: Missing required columns:", missing_columns)
    sys.exit(1)

# ============================================================
# IDENTIFY FEATURE COLUMNS
# ============================================================

feature_columns = [
    col for col in df.columns
    if col not in METADATA_COLUMNS
]

if not feature_columns:
    print("ERROR: No numerical feature columns found.")
    sys.exit(1)

print("\nNumber of input feature columns:", len(feature_columns))

# ============================================================
# CONVERT FEATURES TO NUMERIC
# ============================================================

df[feature_columns] = df[feature_columns].apply(
    pd.to_numeric,
    errors="coerce"
)

# Replace infinite values with missing values.
df[feature_columns] = df[feature_columns].replace(
    [float("inf"), float("-inf")],
    float("nan")
)

# Remove rows without any usable feature values.
df = df.dropna(
    subset=feature_columns,
    how="all"
).copy()

if df.empty:
    print("ERROR: No usable feature rows remain.")
    sys.exit(1)

# ============================================================
# AGGREGATE FEATURES PER VIDEO
# ============================================================

print("\nAggregating features for each video...")

grouped = df.groupby(
    GROUP_COLUMNS,
    sort=True,
    dropna=False
)[feature_columns]

mean_features = grouped.mean().add_suffix("_mean")
std_features = grouped.std().fillna(0).add_suffix("_std")
min_features = grouped.min().add_suffix("_min")
max_features = grouped.max().add_suffix("_max")

# ============================================================
# COMBINE AGGREGATED FEATURES
# ============================================================

video_df = pd.concat(
    [
        mean_features,
        std_features,
        min_features,
        max_features
    ],
    axis=1
).reset_index()

# ============================================================
# ADD FRAME COUNTS
# ============================================================

frame_counts = (
    df.groupby(GROUP_COLUMNS, sort=True, dropna=False)
    .size()
    .reset_index(name="frame_count")
)

video_df = video_df.merge(
    frame_counts,
    on=GROUP_COLUMNS,
    how="left",
    validate="one_to_one"
)

# ============================================================
# VALIDATE OUTPUT
# ============================================================

if video_df.columns.duplicated().any():
    duplicates = video_df.columns[
        video_df.columns.duplicated()
    ].tolist()

    print("ERROR: Duplicate output columns:", duplicates)
    sys.exit(1)

if video_df.empty:
    print("ERROR: Aggregation produced no video samples.")
    sys.exit(1)

# ============================================================
# SAVE DATASET
# ============================================================

video_df.to_csv(
    OUTPUT_FILE,
    index=False
)

# ============================================================
# DISPLAY RESULTS
# ============================================================

print("\n==============================================")
print("AGGREGATION COMPLETED")
print("==============================================")

print("\nOriginal frame rows:", len(df))
print("Video-level samples:", len(video_df))
print("Total output columns:", len(video_df.columns))
print("Output feature columns:", len(video_df.columns) - 3)

print("\nExercise distribution:")
print(video_df["exercise"].value_counts())

print("\nLabel distribution:")
print(video_df["label"].value_counts())

print("\nDuplicate column names:")
print(video_df.columns[video_df.columns.duplicated()].tolist())

print("\nMissing values:", video_df.isna().sum().sum())

print("\nOutput file:")
print(os.path.abspath(OUTPUT_FILE))

print("\nFirst five rows:")
print(video_df.head().to_string(index=False))

print("\n==============================================")
print("DONE")
print("==============================================")

