from flask import Flask, render_template, request, jsonify
from models.resume_parser import analyze_resume
from models.question_generator import generate_questions
from models.evaluator import evaluate_answer, evaluate_answers, generate_followup
import os

app = Flask(__name__)

UPLOAD_FOLDER = "uploads/resumes"
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

os.makedirs(UPLOAD_FOLDER, exist_ok=True)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/setup")
def setup():
    return render_template("setup.html")


# ADD THIS LIST AT TOP
CODING_ROLES = [
    "Java Developer",
    "Frontend Developer",
    "Backend Developer",
    "DevOps Engineer"
]


@app.route("/start_interview", methods=["POST"])
def start_interview():

    role = request.form.get("role")
    level = request.form.get("level")

    resume = request.files["resume"]

    skills = []

    if resume:
        path = os.path.join(app.config["UPLOAD_FOLDER"], resume.filename)
        resume.save(path)

        resume_data = analyze_resume(path)
        skills = resume_data.get("skills", [])

    questions = generate_questions(role, level, skills)

    # 🔥 SEND FLAG TO FRONTEND
    is_coding_role = role in CODING_ROLES

    return render_template(
        "interview.html",
        questions=questions,
        is_coding_role=is_coding_role
    )



@app.route("/submit_interview", methods=["POST"])
def submit_interview():

    try:
        data = request.get_json()

        if not data:
            return jsonify({"error": "No data received"}), 400

        answers = data.get("answers", [])
        questions = data.get("questions", [])

        # 🔥 IMPORTANT FIX (avoid crash)
        min_len = min(len(questions), len(answers))

        questions = questions[:min_len]
        answers = answers[:min_len]

        if min_len == 0:
            return jsonify({
                "score": 0,
                "performance": "Beginner",
                "strengths": [],
                "weaknesses": [],
                "skills": {},
                "details": [],
                "suggestions": ["No answers provided"]
            })

        feedback = evaluate_answers(questions, answers)

        return jsonify(feedback)

    except Exception as e:
        print("SERVER ERROR:", e)
        return jsonify({"error": str(e)}), 500


@app.route("/analyze_answer", methods=["POST"])
def analyze_answer():

    data = request.json

    question = data.get("question")
    answer = data.get("answer")

    result = evaluate_answer(question, answer)

    followup = None

    if result["level"] == "weak":
        followup = generate_followup(question, result["missing"])

    return jsonify({
        "level": result["level"],
        "followup": followup
    })

@app.route("/result")
def result():
    return render_template("result.html")

if __name__ == "__main__":
    app.run(debug=True)