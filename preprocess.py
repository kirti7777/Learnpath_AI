"""
LearnPath AI - Data Preprocessing Pipeline
===========================================
Handles:
  A) Custom Career-Skill Dataset  - always present, used by the ML recommendation model
  B) OULAD Dataset (optional)     - requires manual download from Open University

Usage:
    python ml/preprocess.py

Output files in data/processed/:
    career_skills_processed.csv        - cleaned career-skill gap matrix
    student_profiles_processed.csv     - cleaned simulated student profiles
    career_topics_processed.csv        - cleaned topics / roadmap data
    oulad_student_info_processed.csv   - OULAD student info (if downloaded)
    oulad_assessment_processed.csv     - OULAD assessment scores (if downloaded)
    oulad_registration_processed.csv   - OULAD registration data (if downloaded)
    dataset_validation_report.txt      - validation summary report
"""

import os
import sys
import numpy as np
import pandas as pd
from sklearn.preprocessing import LabelEncoder, MinMaxScaler

# ---------------------------------------------------------------------------
# PATH CONFIGURATION
# ---------------------------------------------------------------------------

# Resolve project root (parent of ml/)
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

CUSTOM_DIR    = os.path.join(PROJECT_ROOT, "data", "custom")
RAW_DIR       = os.path.join(PROJECT_ROOT, "data", "raw")
PROCESSED_DIR = os.path.join(PROJECT_ROOT, "data", "processed")

# Input files
CAREER_SKILLS_CSV    = os.path.join(CUSTOM_DIR, "career_skills.csv")
CAREER_TOPICS_CSV    = os.path.join(CUSTOM_DIR, "career_topics.csv")
STUDENT_PROFILES_CSV = os.path.join(CUSTOM_DIR, "student_skill_profiles.csv")

# OULAD input files (optional)
OULAD_STUDENT_INFO  = os.path.join(RAW_DIR, "studentInfo.csv")
OULAD_ASSESSMENT    = os.path.join(RAW_DIR, "studentAssessment.csv")
OULAD_REGISTRATION  = os.path.join(RAW_DIR, "studentRegistration.csv")

# Output files
OUT_SKILLS     = os.path.join(PROCESSED_DIR, "career_skills_processed.csv")
OUT_PROFILES   = os.path.join(PROCESSED_DIR, "student_profiles_processed.csv")
OUT_TOPICS     = os.path.join(PROCESSED_DIR, "career_topics_processed.csv")
OUT_OULAD_INFO = os.path.join(PROCESSED_DIR, "oulad_student_info_processed.csv")
OUT_OULAD_ASMT = os.path.join(PROCESSED_DIR, "oulad_assessment_processed.csv")
OUT_OULAD_REG  = os.path.join(PROCESSED_DIR, "oulad_registration_processed.csv")
OUT_REPORT     = os.path.join(PROCESSED_DIR, "dataset_validation_report.txt")

os.makedirs(PROCESSED_DIR, exist_ok=True)

# Validation log accumulator
validation_lines = []


def log(msg):
    """Print to console and append to validation report."""
    print(msg)
    validation_lines.append(msg)


# ---------------------------------------------------------------------------
# SHARED UTILITIES
# ---------------------------------------------------------------------------

def remove_duplicates(df, label):
    before = len(df)
    df = df.drop_duplicates()
    removed = before - len(df)
    log("  [Duplicates]  {}: removed {} duplicate rows ({} -> {})".format(
        label, removed, before, len(df)))
    return df


def report_missing(df, label):
    missing = df.isnull().sum()
    has_missing = missing[missing > 0]
    if has_missing.empty:
        log("  [Missing]     {}: no missing values found (OK)".format(label))
    else:
        log("  [Missing]     {}: columns with nulls:".format(label))
        for col, count in has_missing.items():
            pct = round(count / len(df) * 100, 1)
            log("                  {}: {} nulls ({}%)".format(col, count, pct))


def fill_missing_str(df, columns, fill="Unknown"):
    for col in columns:
        if col in df.columns:
            before = df[col].isnull().sum()
            df[col] = df[col].fillna(fill)
            if before:
                log("  [Fill]        '{}': {} nulls -> '{}'".format(col, before, fill))
    return df


def fill_missing_num(df, columns, strategy="median"):
    for col in columns:
        if col in df.columns and df[col].isnull().any():
            fill_val = df[col].median() if strategy == "median" else df[col].mean()
            before = df[col].isnull().sum()
            df[col] = df[col].fillna(fill_val)
            log("  [Fill]        '{}': {} nulls -> {} ({:.2f})".format(
                col, before, strategy, fill_val))
    return df


def encode_label(df, columns):
    """Add integer-encoded columns (suffix _encoded) for categorical fields."""
    le = LabelEncoder()
    for col in columns:
        if col in df.columns:
            df["{}_encoded".format(col)] = le.fit_transform(df[col].astype(str))
            log("  [Encode]      '{}' -> '{}_encoded' ({} unique values)".format(
                col, col, df[col].nunique()))
    return df


def scale_minmax(df, columns):
    """Add MinMax-scaled columns (suffix _scaled) for numerical fields."""
    scaler = MinMaxScaler()
    existing = [c for c in columns if c in df.columns]
    if existing:
        df[["{}_scaled".format(c) for c in existing]] = scaler.fit_transform(df[existing])
        for c in existing:
            log("  [Scale]       '{}' -> '{}_scaled' (MinMax 0-1)".format(c, c))
    return df


# ---------------------------------------------------------------------------
# SECTION A-1: CAREER SKILLS DATASET
# ---------------------------------------------------------------------------

def process_career_skills():
    log("\n" + "=" * 70)
    log("SECTION A-1: Custom Career Skills Dataset (career_skills.csv)")
    log("=" * 70)

    df = pd.read_csv(CAREER_SKILLS_CSV)
    log("  Loaded {} rows x {} columns".format(len(df), len(df.columns)))

    # Clean column names
    df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")

    df = remove_duplicates(df, "career_skills")
    report_missing(df, "career_skills")

    # Fill optional string columns
    df = fill_missing_str(df, ["prerequisite_topic", "resource_url"], fill="None")

    # Type enforcement
    num_cols = ["current_proficiency", "required_proficiency", "skill_gap",
                "priority", "estimated_hours"]
    for col in num_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    df = fill_missing_num(df, num_cols)

    # Validate proficiency range (1-3)
    for col in ["current_proficiency", "required_proficiency"]:
        if col in df.columns:
            invalid = df[~df[col].between(1, 3)]
            if not invalid.empty:
                log("  [Warning]     '{}': {} values outside [1,3] - clamping".format(
                    col, len(invalid)))
                df[col] = df[col].clip(1, 3)

    # Recalculate skill_gap to ensure consistency
    df["skill_gap"] = (df["required_proficiency"] - df["current_proficiency"]).clip(lower=0)
    log("  [Computed]    skill_gap recalculated from required - current (clamped >= 0)")

    # Skill gap severity category
    df["gap_severity"] = df["skill_gap"].map(
        {0: "None", 1: "Moderate", 2: "High"}).fillna("Unknown")
    log("  [Derived]     gap_severity column added (None / Moderate / High)")

    # Label encoding for ML
    df = encode_label(df, ["career_name", "skill_name", "gap_severity"])

    # MinMax scaling
    df = scale_minmax(df, ["current_proficiency", "required_proficiency",
                            "skill_gap", "estimated_hours", "priority"])

    df.to_csv(OUT_SKILLS, index=False)
    log("  [SAVED]  {} ({} rows)".format(OUT_SKILLS, len(df)))
    return df


# ---------------------------------------------------------------------------
# SECTION A-2: STUDENT SKILL PROFILES
# ---------------------------------------------------------------------------

def process_student_profiles():
    log("\n" + "=" * 70)
    log("SECTION A-2: Simulated Student Skill Profiles (student_skill_profiles.csv)")
    log("=" * 70)
    log("  NOTE: CUSTOM-CREATED training data - NOT real student data.")

    df = pd.read_csv(STUDENT_PROFILES_CSV)
    log("  Loaded {} rows x {} columns".format(len(df), len(df.columns)))

    df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")
    df = remove_duplicates(df, "student_profiles")
    report_missing(df, "student_profiles")

    df = fill_missing_str(df, ["prior_coursework"], fill="None")

    num_cols = ["current_proficiency", "required_proficiency", "skill_gap",
                "experience_months", "study_hours_per_week", "assessment_score"]
    for col in num_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")
    df = fill_missing_num(df, num_cols)

    # Proficiency clamping
    for col in ["current_proficiency", "required_proficiency"]:
        if col in df.columns:
            df[col] = df[col].clip(1, 3)

    # Recalculate skill gap
    df["skill_gap"] = (df["required_proficiency"] - df["current_proficiency"]).clip(lower=0)

    # Readiness score (0-100)
    df["readiness_score"] = df["assessment_score"].clip(0, 100)
    log("  [Derived]     readiness_score column mapped from assessment_score")

    # Experience band
    bins   = [-1, 0, 6, 12, 24, 1000]
    labels = ["No Experience", "0-6 Months", "6-12 Months", "12-24 Months", "24+ Months"]
    df["experience_band"] = pd.cut(df["experience_months"], bins=bins, labels=labels)
    log("  [Derived]     experience_band categorical column added")

    # Encode
    df = encode_label(df, ["career_name", "skill_name", "experience_band"])

    # Scale
    df = scale_minmax(df, ["current_proficiency", "skill_gap",
                            "experience_months", "study_hours_per_week",
                            "readiness_score"])

    df.to_csv(OUT_PROFILES, index=False)
    log("  [SAVED]  {} ({} rows)".format(OUT_PROFILES, len(df)))
    return df


# ---------------------------------------------------------------------------
# SECTION A-3: CAREER TOPICS / ROADMAP DATA
# ---------------------------------------------------------------------------

def process_career_topics():
    log("\n" + "=" * 70)
    log("SECTION A-3: Career Topics / Roadmap Data (career_topics.csv)")
    log("=" * 70)

    df = pd.read_csv(CAREER_TOPICS_CSV)
    log("  Loaded {} rows x {} columns".format(len(df), len(df.columns)))

    df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")
    df = remove_duplicates(df, "career_topics")
    report_missing(df, "career_topics")

    df = fill_missing_str(df, ["prerequisite_topic", "resource_url"], fill="None")

    num_cols = ["phase", "priority", "estimated_hours"]
    for col in num_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")
    df = fill_missing_num(df, num_cols)

    # Encode
    df = encode_label(df, ["career_name", "phase_title", "milestone_type"])

    # Scale
    df = scale_minmax(df, ["phase", "priority", "estimated_hours"])

    df.to_csv(OUT_TOPICS, index=False)
    log("  [SAVED]  {} ({} rows)".format(OUT_TOPICS, len(df)))
    return df


# ---------------------------------------------------------------------------
# SECTION B: OULAD DATASET (Optional)
# ---------------------------------------------------------------------------

OULAD_DOWNLOAD_MSG = """
+---------------------------------------------------------------------+
|          OULAD FILES NOT FOUND -- ACTION REQUIRED                   |
+---------------------------------------------------------------------+
| Download the OULAD dataset from:                                    |
|   https://analyse.kmi.open.ac.uk/open_dataset                      |
|                                                                     |
| Place these CSV files inside:  data/raw/                            |
|   - studentInfo.csv                                                 |
|   - studentAssessment.csv                                           |
|   - studentRegistration.csv                                         |
|                                                                     |
| Then re-run:   python ml/preprocess.py                              |
|                                                                     |
| The application and custom dataset work without OULAD files.       |
+---------------------------------------------------------------------+
"""


def process_oulad_student_info():
    if not os.path.exists(OULAD_STUDENT_INFO):
        return None

    log("\n" + "=" * 70)
    log("SECTION B-1: OULAD studentInfo.csv")
    log("=" * 70)

    df = pd.read_csv(OULAD_STUDENT_INFO)
    log("  Loaded {} rows x {} columns".format(len(df), len(df.columns)))

    df.columns = df.columns.str.strip().str.lower()
    df = remove_duplicates(df, "oulad_student_info")
    report_missing(df, "oulad_student_info")

    str_cols = [c for c in ["gender", "region", "highest_education",
                             "disability", "final_result", "imd_band",
                             "age_band"] if c in df.columns]
    df = fill_missing_str(df, str_cols, fill="Unknown")

    num_cols = [c for c in ["studied_credits", "num_of_prev_attempts"] if c in df.columns]
    df = fill_missing_num(df, num_cols, strategy="median")

    df = encode_label(df, [c for c in str_cols if c in df.columns])
    df = scale_minmax(df, [c for c in num_cols if c in df.columns])

    df.to_csv(OUT_OULAD_INFO, index=False)
    log("  [SAVED]  {} ({} rows)".format(OUT_OULAD_INFO, len(df)))
    return df


def process_oulad_assessment():
    if not os.path.exists(OULAD_ASSESSMENT):
        return None

    log("\n" + "=" * 70)
    log("SECTION B-2: OULAD studentAssessment.csv")
    log("=" * 70)

    df = pd.read_csv(OULAD_ASSESSMENT)
    log("  Loaded {} rows x {} columns".format(len(df), len(df.columns)))

    df.columns = df.columns.str.strip().str.lower()
    df = remove_duplicates(df, "oulad_assessment")
    report_missing(df, "oulad_assessment")

    if "score" in df.columns:
        df["score"] = pd.to_numeric(df["score"], errors="coerce")
        df["score_missing"] = df["score"].isnull().astype(int)
        df = fill_missing_num(df, ["score"], strategy="median")
        df = scale_minmax(df, ["score"])
        log("  [Derived]     score_missing flag added (1 = no submission)")

    if "date_submitted" in df.columns:
        df["date_submitted"] = pd.to_numeric(df["date_submitted"], errors="coerce")
        df = fill_missing_num(df, ["date_submitted"], strategy="median")

    df.to_csv(OUT_OULAD_ASMT, index=False)
    log("  [SAVED]  {} ({} rows)".format(OUT_OULAD_ASMT, len(df)))
    return df


def process_oulad_registration():
    if not os.path.exists(OULAD_REGISTRATION):
        return None

    log("\n" + "=" * 70)
    log("SECTION B-3: OULAD studentRegistration.csv")
    log("=" * 70)

    df = pd.read_csv(OULAD_REGISTRATION)
    log("  Loaded {} rows x {} columns".format(len(df), len(df.columns)))

    df.columns = df.columns.str.strip().str.lower()
    df = remove_duplicates(df, "oulad_registration")
    report_missing(df, "oulad_registration")

    if "date_unregistration" in df.columns:
        df["is_withdrawn"] = df["date_unregistration"].notnull().astype(int)
        df["date_unregistration"] = pd.to_numeric(
            df["date_unregistration"], errors="coerce").fillna(-1)
        log("  [Derived]     is_withdrawn flag added (1 = student withdrew)")

    df.to_csv(OUT_OULAD_REG, index=False)
    log("  [SAVED]  {} ({} rows)".format(OUT_OULAD_REG, len(df)))
    return df


# ---------------------------------------------------------------------------
# SECTION C: ML READINESS VALIDATION
# ---------------------------------------------------------------------------

def validate_for_ml(skills_df, profiles_df):
    log("\n" + "=" * 70)
    log("SECTION C: ML Readiness Validation")
    log("=" * 70)

    required_features = [
        "career_name_encoded",
        "skill_name_encoded",
        "current_proficiency",
        "required_proficiency",
        "skill_gap",
        "estimated_hours",
        "priority"
    ]
    target_col = "skill_gap"

    log("\n  Career Skills dataset -- feature check:")
    missing_feats = [f for f in required_features if f not in skills_df.columns]
    if missing_feats:
        log("  [WARNING]  Missing features: {}".format(missing_feats))
    else:
        log("  [OK]  All required ML features present in career_skills_processed.csv")

    log("  Target variable '{}' range: {:.0f} - {:.0f}".format(
        target_col, skills_df[target_col].min(), skills_df[target_col].max()))
    log("  Careers covered: {}".format(sorted(skills_df["career_name"].unique())))
    log("  Total training samples (skill records): {}".format(len(skills_df)))
    log("  Total student profile records: {}".format(len(profiles_df)))

    gap_counts = skills_df["skill_gap"].value_counts().sort_index()
    log("\n  Skill gap class distribution (0=no gap, 1=moderate, 2=high):")
    for gap_val, count in gap_counts.items():
        pct = round(count / len(skills_df) * 100, 1)
        log("    Gap {}: {} records ({}%)".format(int(gap_val), count, pct))

    log("\n  [READY]  Dataset prepared for Random Forest model training in Step 5.")


# ---------------------------------------------------------------------------
# MAIN PIPELINE
# ---------------------------------------------------------------------------

def main():
    log("=" * 70)
    log("LearnPath AI - Data Preprocessing Pipeline")
    log("=" * 70)
    log("  Project Root : {}".format(PROJECT_ROOT))
    log("  Custom Data  : {}".format(CUSTOM_DIR))
    log("  Raw OULAD    : {}".format(RAW_DIR))
    log("  Output       : {}".format(PROCESSED_DIR))

    # -- A: Custom Dataset ---------------------------------------------------
    skills_df   = process_career_skills()
    profiles_df = process_student_profiles()
    topics_df   = process_career_topics()   # noqa: F841 (used for file generation)

    # -- B: OULAD (optional) -------------------------------------------------
    oulad_missing = not any([
        os.path.exists(OULAD_STUDENT_INFO),
        os.path.exists(OULAD_ASSESSMENT),
        os.path.exists(OULAD_REGISTRATION)
    ])

    if oulad_missing:
        log(OULAD_DOWNLOAD_MSG)
        validation_lines.append(OULAD_DOWNLOAD_MSG)
    else:
        process_oulad_student_info()
        process_oulad_assessment()
        process_oulad_registration()

    # -- C: Validation -------------------------------------------------------
    validate_for_ml(skills_df, profiles_df)

    # -- Write Validation Report ---------------------------------------------
    with open(OUT_REPORT, "w", encoding="utf-8") as f:
        f.write("\n".join(validation_lines))
    log("\n  [SAVED]  Validation report -> {}".format(OUT_REPORT))

    log("\n" + "=" * 70)
    log("Preprocessing complete.")
    log("=" * 70)


if __name__ == "__main__":
    main()
