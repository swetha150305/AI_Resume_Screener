
from flask import Flask, render_template, request
import pdfplumber
from collections import Counter
from datetime import datetime
import os

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Store candidate history temporarily
candidate_history = []

ROLE_SKILLS = {
    "AI/ML Engineer": ["Python", "TensorFlow", "PyTorch", "Scikit-learn",
            "Deep Learning", "NLP", "Computer Vision",
                    "MLOps", "Pandas", "NumPy"],

    "Data Scientist": ["Python", "R", "SQL", "Pandas",
                    "NumPy", "Statistics",
                    "Machine Learning", "Tableau", "Power BI"],

    "Full Stack Developer": ["JavaScript", "React", "Node.js",
                            "Express.js", "MongoDB",
                            "HTML", "CSS", "REST API", "Git"],

    "Frontend Developer": ["HTML", "CSS", "JavaScript",
                        "React", "Vue.js",
                        "Angular", "TypeScript"],

    "Backend Developer": ["Java", "Python", "Node.js",
                        "Spring Boot", "REST API",
                        "SQL", "Docker", "Kubernetes"],

    "Cloud Engineer": ["AWS", "Azure", "Docker",
                    "Kubernetes", "Terraform",
                    "Linux", "CI/CD"],

    "DevOps Engineer": ["Docker", "Kubernetes",
                        "Jenkins", "Terraform",
                        "AWS", "Linux", "Git"],

    "Cybersecurity Analyst": ["Network Security",
                            "Ethical Hacking",
                            "Python", "Linux"],

    "UI/UX Designer": ["Figma", "Adobe XD",
                    "Wireframing",
                    "Prototyping",
                    "User Research"],

    "QA Engineer": ["Selenium",
                    "Automation Testing",
                    "API Testing",
                    "Postman", "Java"]
}

SKILL_COURSES = {
    "Python": "Python for Everybody - Coursera",
    "SQL": "Complete SQL Bootcamp - Udemy",
    "Docker": "Docker Practical Guide - Udemy",
    "AWS": "AWS Cloud Practitioner - Coursera",
    "React": "React Complete Guide - Udemy",
    "Machine Learning": "ML Specialization - Coursera"
}


def extract_text(pdf_path):

    text = ""

    try:
        with pdfplumber.open(pdf_path) as pdf:

            for page in pdf.pages:
                text += page.extract_text() or ""

    except:
        pass

    return text


def analyze_resume(text, required_skills):

    text_lower = text.lower()

    matched = [
        skill for skill in required_skills
        if skill.lower() in text_lower
    ]

    missing = [
        skill for skill in required_skills
        if skill not in matched
    ]

    score = round(
        (len(matched) / len(required_skills)) * 100
    ) if required_skills else 0

    recommended_courses = []

    for skill in missing[:3]:

        recommended_courses.append(
            SKILL_COURSES.get(
                skill,
                f"{skill} Fundamentals - Udemy"
            )
        )

    return {
        "matched": matched,
        "missing": missing,
        "score": score,
        "recommended_courses": recommended_courses
    }


@app.route("/")
def home():

    return render_template(
        "index.html",
        roles=list(ROLE_SKILLS.keys())
    )


@app.route("/upload", methods=["POST"])
def upload():

    job_role = request.form.get("job_role")

    required_skills = ROLE_SKILLS.get(
        job_role,
        []
    )

    files = request.files.getlist("resumes")

    candidates = []

    for file in files:

        if not file or file.filename == "":
            continue

        filename = file.filename

        filepath = os.path.join(
            UPLOAD_FOLDER,
            filename
        )

        file.save(filepath)

        text = extract_text(filepath)

        result = analyze_resume(
            text,
            required_skills
        )

        score = result["score"]

        # Resume Health Meter

        health = {
            "Contact Info": True,
            "Skills": len(result["matched"]) > 0,
            "Projects": "project" in text.lower(),
            "Experience": "experience" in text.lower(),
            "Education": "education" in text.lower()
        }

        # Recruiter Verdict

        if score >= 80:
            verdict = "Excellent profile. Ready for interviews."

        elif score >= 60:
            verdict = "Good profile but needs some improvements."

        else:
            verdict = "Resume needs improvement before applying."

        # Hireability Forecast

        future_score = min(
            score + len(result["missing"]) * 4,
            100
        )

        # Learning Roadmap

        roadmap = []

        for skill in result["missing"]:

            roadmap.append(
                f"Learn {skill}"
            )

        # Career Match

        career_match = {
            "Software Engineer": min(score + 5, 100),
            "Data Analyst": max(score - 10, 50),
            "ML Engineer": score,
            "Backend Developer": min(score + 2, 100)
        }

        candidate = {

            "filename": filename,

            "score": score,

            "matched": result["matched"],

            "missing": result["missing"],

            "recommended_courses":
                result["recommended_courses"],

            "health": health,

            "verdict": verdict,

            "future_score": future_score,

            "roadmap": roadmap,

            "career_match": career_match,

            "role": job_role,

            "date": datetime.now().strftime(
                "%d-%m-%Y %H:%M"
            )
        }

        candidates.append(candidate)

        candidate_history.append(candidate)

        if os.path.exists(filepath):
            os.remove(filepath)

    candidates.sort(
        key=lambda x: x["score"],
        reverse=True
    )

    top_candidate = candidates[0] \
        if candidates else None

    return render_template(

        "index.html",

        roles=list(ROLE_SKILLS.keys()),

        candidates=candidates,

        top_candidate=top_candidate,

        job_role=job_role
    )


@app.route("/analytics")
def analytics():

    total_candidates = len(candidate_history)

    if total_candidates > 0:

        avg_score = round(

            sum(
                c["score"]
                for c in candidate_history
            ) / total_candidates,

            2
        )

        highest_score = max(
            c["score"]
            for c in candidate_history
        )

    else:

        avg_score = 0
        highest_score = 0

    skill_counter = Counter()

    for c in candidate_history:

        for skill in c["matched"]:
            skill_counter[skill] += 1

    top_skills = skill_counter.most_common(10)

    return render_template(

        "analytics.html",

        total_candidates=total_candidates,

        avg_score=avg_score,

        highest_score=highest_score,

        top_skills=top_skills,

        candidates=candidate_history
    )


if __name__ == "__main__":
    app.run(debug=True)

