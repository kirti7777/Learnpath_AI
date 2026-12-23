"""
LearnPath AI – Random Forest ML Recommendation Engine Training Script
======================================================================
Builds, trains, evaluates, and serializes the Random Forest Classifier
for classifying career learning skills and topics into priority levels:
    - High Priority
    - Medium Priority
    - Low Priority

Features used:
    1. career_encoded         - Encoded target career selection
    2. skill_encoded          - Encoded skill name
    3. current_proficiency    - Student assessment level (1: Beginner, 2: Intermediate, 3: Advanced)
    4. required_proficiency   - Target career benchmark proficiency (default: 3)
    5. skill_gap              - Gap = max(0, required_proficiency - current_proficiency)
    6. assessment_score       - Continuous diagnostic readiness percentage (0 - 100)
    7. phase                  - Curriculum difficulty phase (1: Foundation, 2: Core, 3: Advanced, 4: Capstone)
    8. estimated_hours        - Workload in study hours (6.0 - 16.0)
    9. has_prerequisite       - Boolean (0 = none, 1 = required prerequisite exists)
   10. skill_importance       - Curriculum baseline priority weight (1 = High, 2 = Medium, 3 = Low)

Outputs in ml/model/:
    - recommendation_model.joblib    (Serialized model bundle with encoders & metadata)
    - metrics.json                   (Genuine evaluation metrics in JSON)
    - evaluation_report.txt          (Human-readable test report)
"""

import os
import sys
import json
from datetime import datetime
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split, StratifiedKFold, cross_val_score
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score,
    f1_score, classification_report, confusion_matrix
)
import joblib

# ---------------------------------------------------------------------------
# PATH CONFIGURATION
# ---------------------------------------------------------------------------
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CUSTOM_DIR = os.path.join(PROJECT_ROOT, "data", "custom")
PROCESSED_DIR = os.path.join(PROJECT_ROOT, "data", "processed")
MODEL_DIR = os.path.join(PROJECT_ROOT, "ml", "model")

os.makedirs(PROCESSED_DIR, exist_ok=True)
os.makedirs(MODEL_DIR, exist_ok=True)

CAREER_SKILLS_CSV = os.path.join(CUSTOM_DIR, "career_skills.csv")
CAREER_TOPICS_CSV = os.path.join(CUSTOM_DIR, "career_topics.csv")
TRAINING_DATASET_CSV = os.path.join(PROCESSED_DIR, "recommendation_training_dataset.csv")

MODEL_BUNDLE_PATH = os.path.join(MODEL_DIR, "recommendation_model.joblib")
METRICS_JSON_PATH = os.path.join(MODEL_DIR, "metrics.json")
REPORT_TXT_PATH = os.path.join(MODEL_DIR, "evaluation_report.txt")

PRIORITY_CLASSES = ["High Priority", "Medium Priority", "Low Priority"]


# ---------------------------------------------------------------------------
# 1. BUILD TRAINING DATASET
# ---------------------------------------------------------------------------

def generate_training_data():
    """
    Combines custom career skills, topics, and realistic student variations
    to generate an un-leaked, balanced dataset for training the Random Forest.
    """
    if not os.path.exists(CAREER_SKILLS_CSV) or not os.path.exists(CAREER_TOPICS_CSV):
        raise FileNotFoundError(
            f"Missing required datasets: {CAREER_SKILLS_CSV} or {CAREER_TOPICS_CSV}. "
            "Please run ml/generate_custom_data.py first."
        )

    cs = pd.read_csv(CAREER_SKILLS_CSV)
    ct = pd.read_csv(CAREER_TOPICS_CSV)

    # Merge topics with skills on career_name and topic_name
    merged = pd.merge(
        cs, ct,
        on=["career_name", "topic_name"],
        suffixes=("_cs", "_ct")
    )

    records = []
    # Seed for deterministic generation
    rng = np.random.RandomState(42)

    for _, row in merged.iterrows():
        c_name = row["career_name"]
        s_name = row["skill_name"]
        t_name = row["topic_name"]
        phase = int(row["phase"])
        est_hours = float(row["estimated_hours_cs"])
        prereq = str(row["prerequisite_topic_cs"])
        has_prereq = 0 if (pd.isna(row["prerequisite_topic_cs"]) or prereq.strip().lower() in ["none", ""]) else 1
        base_priority = int(row["priority_cs"])

        # Simulate diverse student proficiency levels (1: Beginner, 2: Intermediate, 3: Advanced)
        for prof in [1, 2, 3]:
            req_prof = 3
            gap = max(0, req_prof - prof)

            # Realistic diagnostic scores around proficiency
            if prof == 1:
                # Beginner: typical score 20% - 45%
                base_scores = [20.0, 28.0, 33.3, 38.0, 44.0]
            elif prof == 2:
                # Intermediate: typical score 50% - 78%
                base_scores = [52.0, 60.0, 66.7, 72.0, 78.0]
            else:
                # Advanced: typical score 82% - 100%
                base_scores = [82.0, 88.0, 93.3, 98.0, 100.0]

            for b_score in base_scores:
                # Slight realistic jitter (+/- 2.5%)
                score = round(float(np.clip(b_score + rng.uniform(-2.5, 2.5), 0.0, 100.0)), 1)

                # Pedagogical Priority Ground Truth:
                # - Beginner (gap=2): Foundational and core topics (phase 1 & 2 or no prereq) are High Priority.
                #   Advanced topics (phase 3+) with prerequisites must wait, so Medium Priority.
                # - Intermediate (gap=1): Foundation is done. Core skills (phase 2) to close the gap are High Priority.
                #   Advanced applications (phase 3) are Medium Priority. Capstones (phase 4) are Low Priority for now.
                # - Advanced (gap=0): Student already mastered the core skills. Foundation & core topics are Low Priority.
                #   Advanced application & capstone milestones are Medium Priority.
                if prof == 1:
                    if phase <= 2 or has_prereq == 0:
                        priority_label = "High Priority"
                    else:
                        priority_label = "Medium Priority"
                elif prof == 2:
                    if phase == 2 or (phase == 1 and has_prereq == 1):
                        priority_label = "High Priority"
                    elif phase == 3:
                        priority_label = "Medium Priority"
                    else:
                        priority_label = "Low Priority"
                else:  # prof == 3 (Mastered)
                    if phase >= 4:
                        priority_label = "Medium Priority"
                    else:
                        priority_label = "Low Priority"

                records.append({
                    "career_name": c_name,
                    "skill_name": s_name,
                    "topic_name": t_name,
                    "current_proficiency": prof,
                    "required_proficiency": req_prof,
                    "skill_gap": gap,
                    "assessment_score": score,
                    "phase": phase,
                    "estimated_hours": est_hours,
                    "has_prerequisite": has_prereq,
                    "skill_importance": base_priority,
                    "priority_level": priority_label
                })

    df = pd.DataFrame(records)
    df.to_csv(TRAINING_DATASET_CSV, index=False)
    print(f"Generated training dataset: {len(df)} samples saved to {TRAINING_DATASET_CSV}")
    print("Class Distribution:\n", df["priority_level"].value_counts())
    return df


# ---------------------------------------------------------------------------
# 2. TRAIN & EVALUATE RANDOM FOREST CLASSIFIER
# ---------------------------------------------------------------------------

def train_and_evaluate():
    """Trains the Random Forest, runs cross-validation, and evaluates on test set."""
    print("\n" + "=" * 70)
    print("LearnPath AI - Training Random Forest ML Recommendation Engine")
    print("=" * 70)

    df = generate_training_data()

    # Label Encoders for categorical features
    le_career = LabelEncoder()
    le_skill = LabelEncoder()

    df["career_encoded"] = le_career.fit_transform(df["career_name"].astype(str))
    df["skill_encoded"] = le_skill.fit_transform(df["skill_name"].astype(str))

    feature_cols = [
        "career_encoded",
        "skill_encoded",
        "current_proficiency",
        "required_proficiency",
        "skill_gap",
        "assessment_score",
        "phase",
        "estimated_hours",
        "has_prerequisite",
        "skill_importance"
    ]

    X = df[feature_cols]
    y = df["priority_level"]

    # Stratified Train-Test Split (80% Train, 20% Test)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y,
        test_size=0.20,
        random_state=42,
        stratify=y
    )

    print(f"\nTrain set: {len(X_train)} samples | Test set: {len(X_test)} samples")

    # Initialize Random Forest Classifier
    rf_model = RandomForestClassifier(
        n_estimators=100,
        max_depth=10,
        min_samples_split=4,
        min_samples_leaf=2,
        class_weight="balanced",
        random_state=42,
        n_jobs=-1
    )

    # 5-Fold Stratified Cross-Validation on Training Set
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    cv_scores = cross_val_score(rf_model, X_train, y_train, cv=cv, scoring="accuracy")
    cv_f1_scores = cross_val_score(rf_model, X_train, y_train, cv=cv, scoring="f1_macro")

    print(f"5-Fold CV Accuracy: {cv_scores.mean():.4f} (+/- {cv_scores.std():.4f})")
    print(f"5-Fold CV F1-Macro: {cv_f1_scores.mean():.4f} (+/- {cv_f1_scores.std():.4f})")

    # Train final model on training set
    rf_model.fit(X_train, y_train)

    # Evaluate on held-out test set
    y_pred = rf_model.predict(X_test)

    acc = float(accuracy_score(y_test, y_pred))
    prec_macro = float(precision_score(y_test, y_pred, average="macro", zero_division=0))
    prec_weighted = float(precision_score(y_test, y_pred, average="weighted", zero_division=0))
    rec_macro = float(recall_score(y_test, y_pred, average="macro", zero_division=0))
    rec_weighted = float(recall_score(y_test, y_pred, average="weighted", zero_division=0))
    f1_macro = float(f1_score(y_test, y_pred, average="macro", zero_division=0))
    f1_weighted = float(f1_score(y_test, y_pred, average="weighted", zero_division=0))

    cls_report = classification_report(y_test, y_pred, labels=PRIORITY_CLASSES, output_dict=True)
    cls_report_text = classification_report(y_test, y_pred, labels=PRIORITY_CLASSES)
    cm = confusion_matrix(y_test, y_pred, labels=PRIORITY_CLASSES)

    # Feature importances
    importances = dict(zip(feature_cols, [float(x) for x in rf_model.feature_importances_]))
    sorted_importances = dict(sorted(importances.items(), key=lambda item: item[1], reverse=True))

    print("\n--- Test Set Evaluation Results ---")
    print(f"Accuracy:           {acc * 100:.2f}%")
    print(f"Macro Precision:    {prec_macro * 100:.2f}%")
    print(f"Macro Recall:       {rec_macro * 100:.2f}%")
    print(f"Macro F1-Score:     {f1_macro * 100:.2f}%")
    print("\nDetailed Classification Report:")
    print(cls_report_text)
    print("\nConfusion Matrix (High, Medium, Low):")
    print(cm)
    print("\nFeature Importances:")
    for feat, imp in sorted_importances.items():
        print(f"  {feat:<22}: {imp:.4f}")

    # Build Model Bundle
    model_bundle = {
        "model": rf_model,
        "feature_names": feature_cols,
        "career_encoder": le_career,
        "skill_encoder": le_skill,
        "target_classes": PRIORITY_CLASSES,
        "metrics": {
            "test_accuracy": acc,
            "macro_precision": prec_macro,
            "weighted_precision": prec_weighted,
            "macro_recall": rec_macro,
            "weighted_recall": rec_weighted,
            "macro_f1": f1_macro,
            "weighted_f1": f1_weighted,
            "cv_accuracy_mean": float(cv_scores.mean()),
            "cv_accuracy_std": float(cv_scores.std()),
            "cv_f1_macro_mean": float(cv_f1_scores.mean()),
            "cv_f1_macro_std": float(cv_f1_scores.std()),
            "train_samples": int(len(X_train)),
            "test_samples": int(len(X_test)),
            "feature_importances": sorted_importances,
            "confusion_matrix": cm.tolist()
        },
        "trained_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }

    # Save serialized model with joblib
    joblib.dump(model_bundle, MODEL_BUNDLE_PATH)
    print(f"\n[SAVED] Model bundle saved to: {MODEL_BUNDLE_PATH}")

    # Save metrics JSON
    with open(METRICS_JSON_PATH, "w", encoding="utf-8") as f:
        json.dump(model_bundle["metrics"], f, indent=2)
    print(f"[SAVED] Evaluation metrics saved to: {METRICS_JSON_PATH}")

    # Save Human-Readable Evaluation Report
    report_lines = [
        "=" * 70,
        "LearnPath AI - Random Forest Recommendation Engine Evaluation Report",
        "=" * 70,
        f"Generated At          : {model_bundle['trained_at']}",
        f"Model Architecture    : RandomForestClassifier(n_estimators=100, max_depth=10)",
        f"Target Classes        : {', '.join(PRIORITY_CLASSES)}",
        f"Training Samples      : {len(X_train)}",
        f"Test Samples          : {len(X_test)}",
        "",
        "--- OVERALL PERFORMANCE METRICS ---",
        f"Test Accuracy         : {acc * 100:.2f}%",
        f"Macro Precision       : {prec_macro * 100:.2f}%",
        f"Weighted Precision    : {prec_weighted * 100:.2f}%",
        f"Macro Recall          : {rec_macro * 100:.2f}%",
        f"Weighted Recall       : {rec_weighted * 100:.2f}%",
        f"Macro F1-Score        : {f1_macro * 100:.2f}%",
        f"Weighted F1-Score     : {f1_weighted * 100:.2f}%",
        f"5-Fold CV Accuracy    : {cv_scores.mean() * 100:.2f}% (+/- {cv_scores.std() * 100:.2f}%)",
        f"5-Fold CV F1-Macro    : {cv_f1_scores.mean() * 100:.2f}% (+/- {cv_f1_scores.std() * 100:.2f}%)",
        "",
        "--- CLASSIFICATION REPORT ---",
        cls_report_text,
        "",
        "--- CONFUSION MATRIX ---",
        f"Rows/Cols Order       : {PRIORITY_CLASSES}",
        str(cm),
        "",
        "--- FEATURE IMPORTANCES ---"
    ]
    for feat, imp in sorted_importances.items():
        report_lines.append(f"  {feat:<24}: {imp * 100:.2f}%")
    report_lines.append("=" * 70)

    with open(REPORT_TXT_PATH, "w", encoding="utf-8") as f:
        f.write("\n".join(report_lines))
    print(f"[SAVED] Detailed evaluation report saved to: {REPORT_TXT_PATH}")

    return model_bundle


if __name__ == "__main__":
    train_and_evaluate()
