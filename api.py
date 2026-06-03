import json
import os
import uuid
from pathlib import Path
from flask import Flask, request, jsonify
from flask_cors import CORS
from werkzeug.utils import secure_filename

from config.settings import UPLOAD_FOLDER, RESULTS_FOLDER
from src.utils import extract_text_from_file, extract_pdf_as_json, save_results
from src.resume_analyzer import ResumeAnalyzer
from src.ats_analyzer import ATSAnalyzer
from src.mock_interview import MockInterview

# Ensure upload and results folders exist
Path(UPLOAD_FOLDER).mkdir(parents=True, exist_ok=True)
Path(RESULTS_FOLDER).mkdir(parents=True, exist_ok=True)

app = Flask(__name__)
CORS(app)

# In-memory store for stateful objects
state = {
    "resume": None,
    "ats": None,
    "interviews": {}
}


def save_uploaded_file(uploaded_file):
    filename = secure_filename(uploaded_file.filename)
    unique_name = f"{uuid.uuid4().hex}_{filename}"
    file_path = Path(UPLOAD_FOLDER) / unique_name
    uploaded_file.save(file_path)
    return str(file_path)


def load_uploaded_text(uploaded_file):
    file_path = save_uploaded_file(uploaded_file)
    if file_path.lower().endswith(".pdf"):
        pdf_json = extract_pdf_as_json(file_path)
        if isinstance(pdf_json, dict) and pdf_json.get("error"):
            raise ValueError(pdf_json["error"])

        text = f"PDF document ({pdf_json.get('num_pages', 0)} pages):\n\n"
        for page in pdf_json.get("pages", []):
            text += f"--- Page {page['page_number']} ---\n"
            text += page.get("text", "") + "\n\n"
        return text

    return extract_text_from_file(file_path)


@app.route("/api/resume/analyze", methods=["POST"])
def analyze_resume():
    print(f"[DEBUG] Headers: {dict(request.headers)}")
    print(f"[DEBUG] Files: {list(request.files.keys())}")
    print(f"[DEBUG] Form: {dict(request.form)}")
    resume_file = request.files.get("resume")
    jd_file = request.files.get("jd")

    if not resume_file or not jd_file:
        return jsonify({"error": "Resume and JD files are required."}), 400

    try:
        resume_text = load_uploaded_text(resume_file)
        jd_text = load_uploaded_text(jd_file)

        analyzer = ResumeAnalyzer()
        analyzer.set_resume(resume_text)
        analyzer.set_jd(jd_text)

        analysis = analyzer.analyze_jd_match()
        improvements = analyzer.generate_improvement_suggestions()

        state["resume"] = analyzer

        return jsonify({
            "analysis": analysis,
            "improvements": improvements,
            "match_score": analysis.get("match_score"),
            "matching_skills": analysis.get("matching_skills", []),
            "missing_skills": analysis.get("missing_skills", [])
        })
    except Exception as exc:
        return jsonify({"error": str(exc)}), 500


@app.route("/api/resume/accept", methods=["POST"])
def accept_resume_improvement():
    data = request.get_json(silent=True) or {}
    improvement_id = data.get("id")

    if state["resume"] is None:
        return jsonify({"error": "Resume analysis session not found."}), 404
    if improvement_id is None:
        return jsonify({"error": "Improvement id is required."}), 400

    try:
        state["resume"].accept_improvement(int(improvement_id))
        return jsonify({"success": True})
    except Exception as exc:
        return jsonify({"error": str(exc)}), 500


@app.route("/api/resume/reject", methods=["POST"])
def reject_resume_improvement():
    data = request.get_json(silent=True) or {}
    improvement_id = data.get("id")

    if state["resume"] is None:
        return jsonify({"error": "Resume analysis session not found."}), 404
    if improvement_id is None:
        return jsonify({"error": "Improvement id is required."}), 400

    try:
        state["resume"].reject_improvement(int(improvement_id))
        return jsonify({"success": True})
    except Exception as exc:
        return jsonify({"error": str(exc)}), 500


@app.route("/api/resume/save", methods=["POST"])
def save_resume():
    if state["resume"] is None:
        return jsonify({"error": "Resume analysis session not found."}), 404

    try:
        file_path = state["resume"].save_improved_resume()
        return jsonify({"success": True, "file_path": file_path})
    except Exception as exc:
        return jsonify({"error": str(exc)}), 500


@app.route("/api/ats/analyze", methods=["POST"])
def analyze_ats():
    print(f"[DEBUG] Headers: {dict(request.headers)}")
    print(f"[DEBUG] Files: {list(request.files.keys())}")
    print(f"[DEBUG] Form: {dict(request.form)}")
    resume_file = request.files.get("resume")
    if not resume_file:
        return jsonify({"error": "Resume file is required."}), 400

    try:
        resume_text = load_uploaded_text(resume_file)
        analyzer = ATSAnalyzer()
        analyzer.set_resume(resume_text)
        analysis = analyzer.analyze_ats_score()
        details = analyzer.get_ats_score_details()

        state["ats"] = analyzer

        return jsonify({
            "analysis": details,
            "ats_score": details.get("ats_score"),
            "strengths": details.get("strengths", []),
            "weaknesses": details.get("weaknesses", []),
            "keywords_to_add": details.get("keywords_to_add", []),
            "formatting_issues": details.get("formatting_issues", [])
        })
    except Exception as exc:
        return jsonify({"error": str(exc)}), 500


@app.route("/api/ats/save", methods=["POST"])
def save_ats_report():
    if state["ats"] is None:
        return jsonify({"error": "ATS analysis session not found."}), 404

    try:
        file_path = state["ats"].save_ats_report()
        return jsonify({"success": True, "file_path": file_path})
    except Exception as exc:
        return jsonify({"error": str(exc)}), 500


@app.route("/api/resume/suggest_roles", methods=["POST"])
def suggest_roles_from_resume():
    """Accepts a resume file and returns suggested roles, inferred level, and detected skills."""
    print(f"[DEBUG] Suggest roles headers: {dict(request.headers)}")
    print(f"[DEBUG] Suggest roles files: {list(request.files.keys())}")
    resume_file = request.files.get('resume')
    if not resume_file:
        return jsonify({"error": "Resume file is required."}), 400

    try:
        resume_text = load_uploaded_text(resume_file)

        analyzer = ResumeAnalyzer()
        analyzer.set_resume(resume_text)
        extracted = analyzer.extract_skills_and_projects() or {}
        skills = []
        if isinstance(extracted, dict):
            skills = extracted.get('skills') or extracted.get('extracted_skills') or []
            if isinstance(skills, dict):
                skills = list(skills.keys())

        # Infer experience level
        import re
        experience_level = 'mid'
        years = re.search(r"(\d+)\+?\s+years", resume_text, re.IGNORECASE)
        if years:
            yrs = int(years.group(1))
            if yrs >= 5:
                experience_level = 'senior'
            elif yrs >= 2:
                experience_level = 'mid'
            else:
                experience_level = 'junior'
        else:
            senior_kw = ['senior', 'lead', 'manager', 'principal', 'staff']
            if any(k in resume_text.lower() for k in senior_kw):
                experience_level = 'senior'

        # Derive suggested roles
        suggested_roles = []
        stext = (resume_text or "").lower()
        def has(keyword):
            return any(keyword in (s or '').lower() for s in skills) or (keyword in stext)

        if has('react') or has('frontend') or has('javascript'):
            suggested_roles.append('Frontend Developer')
        if has('node') or has('django') or has('flask') or has('backend') or has('python') or has('java'):
            suggested_roles.append('Backend Developer')
        if has('fullstack') or (has('react') and has('node')):
            suggested_roles.append('Fullstack Developer')
        if has('data') or has('machine learning') or has('ml') or has('pandas'):
            suggested_roles.append('Data Scientist')
        if has('aws') or has('azure') or has('gcp') or has('devops') or has('docker'):
            suggested_roles.append('DevOps Engineer')
        if not suggested_roles:
            suggested_roles.append('General Interview (based on resume)')

        return jsonify({
            "suggestedRoles": suggested_roles,
            "inferredLevel": experience_level,
            "detectedSkills": skills
        })
    except Exception as exc:
        return jsonify({"error": str(exc)}), 500


@app.route("/api/interview/generate", methods=["POST"])
def generate_interview_questions():
    # Support both JSON and multipart/form-data (resume upload)
    num_questions = 5
    experience_level = None
    skills = []

    # If a file is uploaded, extract resume text and infer skills/level
    if request.files and request.files.get('resume'):
        try:
            resume_file = request.files.get('resume')
            resume_text = load_uploaded_text(resume_file)

            # Use ResumeAnalyzer to extract skills
            analyzer = ResumeAnalyzer()
            analyzer.set_resume(resume_text)
            extracted = analyzer.extract_skills_and_projects() or {}
            # extracted can be dict with 'skills' key or similar
            if isinstance(extracted, dict):
                skills = extracted.get('skills') or extracted.get('extracted_skills') or []
                # if skills is dict keys
                if isinstance(skills, dict):
                    skills = list(skills.keys())

            # Infer experience level from resume_text
            exp_match = None
            try:
                import re
                years = re.search(r"(\d+)\+?\s+years", resume_text, re.IGNORECASE)
                if years:
                    yrs = int(years.group(1))
                    if yrs >= 5:
                        experience_level = 'senior'
                    elif yrs >= 2:
                        experience_level = 'mid'
                    else:
                        experience_level = 'junior'
                else:
                    # Look for senior keywords
                    senior_kw = ['senior', 'lead', 'manager', 'principal', 'staff']
                    if any(k in resume_text.lower() for k in senior_kw):
                        experience_level = 'senior'
            except Exception:
                experience_level = experience_level or 'mid'

            # Fallbacks
            experience_level = experience_level or 'mid'
            num_questions = int(request.form.get('numQuestions', 5))
        except Exception as exc:
            return jsonify({"error": f"Failed processing resume: {str(exc)}"}), 500
    else:
        data = request.get_json(silent=True) or {}
        skills = data.get("skills", [])
        experience_level = data.get("experienceLevel", "mid")
        num_questions = int(data.get("numQuestions", 5))

    try:
        interview = MockInterview(resume_text=resume_text if 'resume_text' in locals() else "")
        interview.generate_questions(num_questions=num_questions, skills=skills, experience_level=experience_level)

        interview_id = uuid.uuid4().hex
        state["interviews"][interview_id] = interview

        # Derive suggested roles from detected skills and resume_text
        suggested_roles = []
        stext = (resume_text or "").lower()
        skill_list = skills if isinstance(skills, list) else (list(skills.keys()) if isinstance(skills, dict) else [])
        def has(keyword):
            return any(keyword in (s or '').lower() for s in skill_list) or (keyword in stext)

        if has('react') or has('frontend') or has('javascript'):
            suggested_roles.append('Frontend Developer')
        if has('node') or has('django') or has('flask') or has('backend') or has('python') or has('java'):
            suggested_roles.append('Backend Developer')
        if has('fullstack') or (has('react') and has('node')):
            suggested_roles.append('Fullstack Developer')
        if has('data') or has('machine learning') or has('ml') or has('pandas'):
            suggested_roles.append('Data Scientist')
        if has('aws') or has('azure') or has('gcp') or has('devops') or has('docker'):
            suggested_roles.append('DevOps Engineer')
        if not suggested_roles:
            suggested_roles.append('General Interview (based on resume)')

        return jsonify({
            "interviewId": interview_id,
            "questions": interview.questions,
            "inferredLevel": experience_level,
            "detectedSkills": skills,
            "suggestedRoles": suggested_roles
        })
    except Exception as exc:
        return jsonify({"error": str(exc)}), 500


@app.route("/api/interview/answer", methods=["POST"])
def submit_interview_answer():
    data = request.get_json(silent=True) or {}
    interview_id = data.get("interviewId")
    answer_text = data.get("answer")

    if not interview_id or not answer_text:
        return jsonify({"error": "Interview ID and answer text are required."}), 400
    interview = state["interviews"].get(interview_id)
    if interview is None:
        return jsonify({"error": "Interview session not found."}), 404

    try:
        result = interview.submit_answer(answer_text)
        return jsonify(result)
    except Exception as exc:
        return jsonify({"error": str(exc)}), 500


@app.route("/api/interview/report/<interview_id>", methods=["GET"])
def get_interview_report(interview_id):
    interview = state["interviews"].get(interview_id)
    if interview is None:
        return jsonify({"error": "Interview session not found."}), 404

    try:
        if not interview.answers:
            report = {
                "overall_score": 0,
                "feedback": "No answers submitted yet.",
                "strengths": [],
                "areas_for_improvement": [],
                "performance_level": "Not started"
            }
        else:
            report = interview.generate_report()
        return jsonify(report)
    except Exception as exc:
        return jsonify({"error": str(exc)}), 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
