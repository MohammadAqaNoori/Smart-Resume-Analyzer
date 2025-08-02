from flask import Flask, render_template, request
import os
import pdfplumber
import spacy
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'


nlp = spacy.load('en_core_web_sm')


os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)


SKILLS = [
    "python", "java", "html", "css", "flask", "django", "sql",
    "javascript", "git", "github", "linux", "oop", "mongodb", "mysql"
]


def extract_text_from_pdf(path):
    text = ""
    with pdfplumber.open(path) as pdf:
        for page in pdf.pages:
            content = page.extract_text()
            if content:
                text += content + "\n"
    return text.strip()

# Main resume analyzer logic
def analyze_resume(text):
    doc = nlp(text)
    found_skills = []

    for token in doc:
        word = token.text.lower()
        if word in SKILLS:
            found_skills.append(word)

    word_count = len(text.split())
    feedback = []
    score = 0

    # Scoring
    if word_count > 300:
        score += 3
    elif word_count > 150:
        score += 2
    else:
        feedback.append("⚠️ Resume is too short. Consider adding more detail.")
        score += 1

    if 'python' in found_skills:
        score += 1
    else:
        feedback.append("⚠️ Consider learning Python — it's in high demand.")

    if 'git' in found_skills:
        score += 1
    else:
        feedback.append("💡 Try adding Git — a must-have for developers.")

    if len(found_skills) >= 5:
        score += 3
    elif len(found_skills) >= 3:
        score += 2
    else:
        score += 1
        feedback.append("❗ Very few tech skills detected. Add more relevant tools or languages.")

    # Role matching
    job_roles = []
    if {'python', 'flask', 'sql'} & set(found_skills):
        job_roles.append("Backend Developer")
    if {'html', 'css', 'javascript'} & set(found_skills):
        job_roles.append("Frontend Developer")
    if {'sql', 'python', 'mongodb'} & set(found_skills):
        job_roles.append("Data Analyst")
    if {'java', 'oop', 'sql'} & set(found_skills):
        job_roles.append("Software Engineer")
    if not job_roles:
        job_roles.append("General Tech Role")

    # Missing skills
    top_role_skills = {
        "Backend Developer": ["python", "flask", "sql", "git"],
        "Frontend Developer": ["html", "css", "javascript", "git"],
        "Data Analyst": ["python", "sql", "mongodb", "excel"],
        "Software Engineer": ["java", "oop", "sql", "git"]
    }

    missing_skills = []
    for role in job_roles:
        for skill in top_role_skills.get(role, []):
            if skill not in found_skills:
                missing_skills.append(skill)

    return {
        "skills": list(set(found_skills)),
        "word_count": word_count,
        "feedback": feedback,
        "score": score,
        "job_roles": list(set(job_roles)),
        "missing_skills": list(set(missing_skills))
    }

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        file = request.files['resume']
        if file.filename != '':
            filename = secure_filename(file.filename)
            save_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(save_path)

            text = extract_text_from_pdf(save_path)
            analysis = analyze_resume(text)

            return render_template(
                'index.html',
                success=True,
                filename=filename,
                resume_text=text,
                skills=analysis['skills'],
                word_count=analysis['word_count'],
                feedback=analysis['feedback'],
                score=analysis['score'],
                job_roles=analysis['job_roles'],
                missing_skills=analysis['missing_skills']
            )

    return render_template('index.html', success=False)

if __name__ == '__main__':
    app.run(debug=True)
