from flask import Flask, render_template, request, redirect, url_for
import sqlite3
import re
from pypdf import PdfReader
import docx

app = Flask(__name__)

STOP_WORDS = {
    "and", "the", "for", "with", "you", "will", "are", "that", "this", "from",
    "have", "has", "our", "your", "role", "work", "team", "years", "experience",
    "knowledge", "strong", "good", "skills", "ability", "using", "such", "into",
    "related", "field", "degree", "bachelor", "familiarity", "issues", "services"
}

def get_db_connection():
    conn = sqlite3.connect("jobs.db")
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS resume_scans (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            company TEXT NOT NULL,
            role TEXT NOT NULL,
            old_score INTEGER NOT NULL,
            new_score INTEGER NOT NULL,
            missing_keywords TEXT,
            old_resume TEXT NOT NULL,
            new_resume TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

# Extract text from uploaded PDF, DOCX, or TXT file
def extract_text_from_file(uploaded_file):
    filename = uploaded_file.filename.lower()
    if filename.endswith(".pdf"):
        reader = PdfReader(uploaded_file)
        return "\n".join(page.extract_text() or "" for page in reader.pages)
    elif filename.endswith(".docx"):
        doc = docx.Document(uploaded_file)
        return "\n".join(para.text for para in doc.paragraphs)
    elif filename.endswith(".txt"):
        return uploaded_file.read().decode("utf-8", errors="ignore")
    return ""

def extract_keywords(text):
    words = re.findall(r"\b[a-zA-Z][a-zA-Z0-9+#.-]{2,}\b", text.lower())
    return set(words) - STOP_WORDS

def calculate_score(jd_words, resume_text):
    if not jd_words:
        return 0, []
    resume_words = extract_keywords(resume_text)
    matched = jd_words.intersection(resume_words)
    missing = sorted(list(jd_words - resume_words))
    score = round((len(matched) / len(jd_words)) * 100)
    return score, missing

def build_ats_resume(role, company, old_resume, missing_keywords):
    top_missing = [kw.upper() if len(kw) <= 3 else kw.capitalize() for kw in missing_keywords[:12]]
    added_skills_line = ", ".join(top_missing) if top_missing else "All core JD keywords already present"
    focus_areas = ", ".join(top_missing[:5]) if top_missing else "scalable software architecture"

    ats_resume = f"""TARGET ROLE: {role.upper()} | TARGET COMPANY: {company.upper()}

PROFESSIONAL SUMMARY
Results-driven Computer Science graduate (B.Tech) targeting the {role} position at {company}. Experienced in building full-stack web applications and AI-ready backend services with hands-on exposure to {focus_areas}.

CORE TECHNICAL SKILLS (ATS-ALIGNED)
• Added Role-Specific Keywords: {added_skills_line}
• Programming & Web Stack: Python, SQL, REST APIs, JSON, Flask, HTML5, CSS3, Git, GitHub

OPTIMIZED PROJECT & EXPERIENCE HIGHLIGHTS
• Engineered and deployed full-stack applications aligned with {role} requirements, integrating {focus_areas} into production-ready workflows.
• Designed relational database schemas, automated text-processing pipelines, and structured API integrations to improve system reliability and accuracy.

ORIGINAL EXTRACTED RESUME CONTENT
{old_resume.strip()}"""
    return ats_resume

@app.route("/", methods=["GET", "POST"])
def index():
    conn = get_db_connection()

    if request.method == "POST":
        company = request.form.get("company", "").strip()
        role = request.form.get("role", "").strip()
        job_desc = request.form.get("job_desc", "").strip()
        uploaded_file = request.files.get("resume_file")

        old_resume = extract_text_from_file(uploaded_file) if uploaded_file else ""
        if not old_resume.strip():
            old_resume = "Could not read text from uploaded file. Please upload a valid PDF, DOCX, or TXT file."

        jd_words = extract_keywords(job_desc)
        old_score, missing = calculate_score(jd_words, old_resume)

        new_resume = build_ats_resume(role, company, old_resume, missing)
        new_score, _ = calculate_score(jd_words, new_resume)

        missing_str = ", ".join(missing[:10]) if missing else "None"

        conn.execute(
            """INSERT INTO resume_scans 
               (company, role, old_score, new_score, missing_keywords, old_resume, new_resume) 
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (company, role, old_score, new_score, missing_str, old_resume, new_resume)
        )
        conn.commit()
        conn.close()
        return redirect(url_for("index"))

    scans = conn.execute("SELECT * FROM resume_scans ORDER BY id DESC").fetchall()
    conn.close()

    latest = scans[0] if scans else None
    return render_template("index.html", scans=scans, latest=latest)

@app.route("/delete/<int:scan_id>", methods=["POST"])
def delete_scan(scan_id):
    conn = get_db_connection()
    conn.execute("DELETE FROM resume_scans WHERE id = ?", (scan_id,))
    conn.commit()
    conn.close()
    return redirect(url_for("index"))

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
