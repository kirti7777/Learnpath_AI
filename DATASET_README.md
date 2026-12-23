# LearnPath AI – Dataset Documentation

## Overview

LearnPath AI uses **two separate datasets** for different purposes.
They are kept strictly separate and must never be mixed.

---

## Dataset A: OULAD (Open University Learning Analytics Dataset)

### What is OULAD?

The Open University Learning Analytics Dataset (OULAD) is a publicly available,
anonymized dataset published by The Open University (UK). It contains demographic
information, course registration records, assignment submission data, and final
assessment results for thousands of students who studied Open University courses
between 2013 and 2014.

### Official Source

> https://analyse.kmi.open.ac.uk/open_dataset

**Citation:**
> Kuzilek, J., Hlosta, M., & Zdrahal, Z. (2017). Open University Learning Analytics dataset.
> *Scientific Data*, 4, 170171. https://doi.org/10.1038/sdata.2017.171

### How OULAD is Used in This Project

OULAD is used **only** for educational engagement and learning analytics patterns, such as:
- Student activity and participation patterns
- Assessment performance distributions
- Registration and withdrawal behaviour

> [!IMPORTANT]
> OULAD does **NOT** contain career or skill-gap labels.
> It is not used for training the career recommendation model.
> OULAD data is kept completely separate from the custom career-skill dataset.

### OULAD Files Required

| File | Purpose |
|------|---------|
| `studentInfo.csv` | Student demographics, education level, final result |
| `studentAssessment.csv` | Scores on coursework assignments |
| `studentRegistration.csv` | Course registration and withdrawal dates |

### Where to Place OULAD Files

```
learnpath-ai/
  data/
    raw/              <-- Place all downloaded OULAD CSV files HERE
      studentInfo.csv
      studentAssessment.csv
      studentRegistration.csv
```

### Download Instructions

1. Visit: https://analyse.kmi.open.ac.uk/open_dataset
2. Click the download link on the page (the dataset is free, no account required).
3. Extract the ZIP archive.
4. Copy `studentInfo.csv`, `studentAssessment.csv`, and `studentRegistration.csv`
   into the `data/raw/` folder in this project.

> [!NOTE]
> The application and the custom career-skill dataset work **independently** without OULAD files.
> OULAD preprocessing is skipped gracefully if the files are not present.

---

## Dataset B: Custom Career-Skill Dataset

### What is this dataset?

This is a **custom-created dataset** specifically designed for the LearnPath AI
recommendation system. It contains structured information about six career paths,
their required skills, learning topics, and simulated student skill profiles.

> [!CAUTION]
> This is **NOT** real university student data. It is carefully authored training data
> created for academic demonstration purposes only.

### Dataset Files

| File | Location | Description |
|------|----------|-------------|
| `career_skills.csv` | `data/custom/` | Career–skill gap matrix: 91 records across 6 careers and 29 skills |
| `career_topics.csv` | `data/custom/` | Learning topics with phases, priorities and resource URLs: 91 records |
| `student_skill_profiles.csv` | `data/custom/` | Simulated student profiles at 3 proficiency levels: 82 records |

### Fields – career_skills.csv

| Column | Type | Description |
|--------|------|-------------|
| `career_name` | String | One of the 6 target career paths |
| `skill_name` | String | Core competency required for the career |
| `current_proficiency` | Integer (1-3) | Simulated student's current skill level |
| `required_proficiency` | Integer (3) | Industry-required level (always 3 = Advanced) |
| `skill_gap` | Integer (0-2) | Gap = required - current |
| `topic_name` | String | Specific learning topic for this skill |
| `topic_description` | String | Plain-language description of what is learned |
| `prerequisite_topic` | String | Topic that must be completed first (None if none) |
| `priority` | Integer (1-3) | Learning priority (1=highest, 3=lowest) |
| `estimated_hours` | Integer | Approximate study hours for this topic |
| `resource_url` | String | Free online resource for self-study |

### Fields – career_topics.csv

| Column | Type | Description |
|--------|------|-------------|
| `career_name` | String | Career path |
| `topic_name` | String | Topic title |
| `phase` | Integer (1-4) | Roadmap phase (1=Foundation to 4=Capstone) |
| `phase_title` | String | Phase name (Foundation / Core Skills / Advanced Application / Capstone) |
| `priority` | Integer (1-3) | Learning priority |
| `estimated_hours` | Integer | Estimated hours |
| `milestone_type` | String | Type: quiz / project / capstone |
| `prerequisite_topic` | String | Required prior topic |
| `resource_url` | String | Free learning resource |

### Fields – student_skill_profiles.csv

| Column | Type | Description |
|--------|------|-------------|
| `student_id` | String | Simulated student identifier (S001-S017) |
| `career_name` | String | Target career path |
| `skill_name` | String | Skill being assessed |
| `current_proficiency` | Integer (1-3) | Current skill level |
| `required_proficiency` | Integer (3) | Required level |
| `skill_gap` | Integer (0-2) | Gap size |
| `experience_months` | Integer | Months of experience in the field |
| `study_hours_per_week` | Integer | Available study hours per week |
| `prior_coursework` | String | Relevant course previously completed |
| `assessment_score` | Integer (0-100) | Percentage score (33=Beginner, 67=Intermediate, 100=Advanced) |

### Career Paths Covered

1. Data Scientist
2. Machine Learning Engineer
3. Python Developer
4. Web Developer
5. Data Analyst
6. Software Developer

### Proficiency Scale

| Level | Label | Assessment Score |
|-------|-------|-----------------|
| 1 | Beginner | 33% |
| 2 | Intermediate | 67% |
| 3 | Advanced | 100% |

---

## Preprocessing

### What preprocessing is performed?

The preprocessing script (`ml/preprocess.py`) applies the following steps to both datasets:

| Step | Description |
|------|-------------|
| **Duplicate removal** | Exact duplicate rows are dropped |
| **Missing value report** | All null values are identified and logged |
| **Missing value imputation** | String nulls filled with `"None"` or `"Unknown"`; numeric nulls filled with median |
| **Type enforcement** | Proficiency and hour columns cast to numeric; invalid values coerced to NaN |
| **Range validation** | Proficiency values clamped to [1, 3] |
| **Skill gap recalculation** | `skill_gap = required_proficiency - current_proficiency` (clamped >= 0) |
| **Derived features** | `gap_severity` (None/Moderate/High), `readiness_score`, `experience_band` |
| **Label encoding** | Categorical columns encoded as integers for ML (suffix `_encoded`) |
| **MinMax scaling** | Numerical features scaled to [0, 1] for ML (suffix `_scaled`) |

### Where are processed files saved?

All processed files go into `data/processed/`:

```
data/processed/
  career_skills_processed.csv        <- Main ML training dataset
  student_profiles_processed.csv     <- Student simulation dataset
  career_topics_processed.csv        <- Roadmap topic dataset
  oulad_student_info_processed.csv   <- OULAD (if downloaded)
  oulad_assessment_processed.csv     <- OULAD (if downloaded)
  oulad_registration_processed.csv   <- OULAD (if downloaded)
  dataset_validation_report.txt      <- Full preprocessing log
```

---

## How to Execute Preprocessing

### Step 1 – Generate custom CSV files (run once)

```powershell
python ml/generate_custom_data.py
```

### Step 2 – Run the preprocessing pipeline

```powershell
python ml/preprocess.py
```

### Step 3 – (Optional) Download OULAD and re-run

1. Download from: https://analyse.kmi.open.ac.uk/open_dataset
2. Place `studentInfo.csv`, `studentAssessment.csv`, `studentRegistration.csv` in `data/raw/`
3. Re-run: `python ml/preprocess.py`

---

## Data Summary

| Dataset | Type | Records | Purpose |
|---------|------|---------|---------|
| `career_skills.csv` | Custom-created | 91 skill records | ML training (skill gap prediction) |
| `career_topics.csv` | Custom-created | 91 topic records | Roadmap generation |
| `student_skill_profiles.csv` | Custom-created (simulated) | 82 student-skill records | Model evaluation |
| `studentInfo.csv` | OULAD (download required) | ~32,593 | Engagement analytics |
| `studentAssessment.csv` | OULAD (download required) | ~173,912 | Assessment analytics |
| `studentRegistration.csv` | OULAD (download required) | ~32,593 | Registration analytics |

---

## What is Real vs. Custom-Created?

| Data | Real or Custom? |
|------|----------------|
| OULAD student demographics and scores | **Real** – anonymized Open University data |
| Career path definitions and skill lists | **Custom-created** for this project |
| Learning topic descriptions and resource URLs | **Custom-created** for this project |
| Student skill profile records (S001-S017) | **Custom-created** (simulated, not real students) |

---

*Last updated: November 2026 | LearnPath AI – University Capstone Project*
