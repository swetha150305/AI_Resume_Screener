# AI Resume Screener - Upgraded Dashboard

A Flask app that screens PDF resumes against role-specific skill requirements,
and includes a built-in analytics dashboard powered by a bundled ATS dataset.

## Features

- **Screener** (`/`): Upload one or more PDF resumes, pick a target job role,
  and get an ATS match score, matched/missing skills, recommended courses,
  and a ranked leaderboard with a "Top Candidate Spotlight".
- **Analytics** (`/analytics`): Charts built from `data/ats_resume_screener_1275.csv`
  showing average ATS score by role, score distribution, most commonly
  missing skills, and candidate counts per role.
- **Dataset** (`/dataset`): Browse the bundled dataset, filter by job role,
  and page through candidate profiles, skill gaps, and suggestions.

## Setup

```bash
pip install -r requirements.txt
python app.py
```

Then open http://127.0.0.1:5000 in your browser.

## Project structure

```
.
├── app.py
├── requirements.txt
├── data/
│   └── ats_resume_screener_1275.csv
├── static/
│   └── style.css
├── templates/
│   ├── index.html
│   ├── analytics.html
│   └── dataset.html
└── uploads/        (temporary storage, cleared after each analysis)
```

## Notes

- Skill matching is done via case-insensitive keyword search against each
  role's required skill list, defined in `ROLE_SKILLS` in `app.py`.
- The bundled dataset (`data/ats_resume_screener_1275.csv`) is used only by
  the Analytics and Dataset pages - it does not affect resume scoring.
  You can swap in the 5,100 or 10,100-row versions by updating
  `DATASET_PATH` in `app.py`.
