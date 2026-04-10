# ================= KEYWORD DATABASE =================

QUESTION_KEYWORDS = {

# ================= JAVA =================
"polymorphism": ["object", "method", "overloading", "overriding", "runtime"],
"oops": ["encapsulation", "inheritance", "abstraction"],
"jdbc": ["database", "connection", "driver", "sql"],
"arraylist": ["dynamic", "array", "list", "resizable"],

# ================= WEB =================
"html": ["structure", "tags", "elements"],
"css": ["style", "layout", "responsive"],
"javascript": ["event", "function", "dom"],
"rest api": ["http", "request", "response", "json"],

# ================= BACKEND =================
"database": ["data", "table", "query"],
"authentication": ["login", "token", "security"],
"api": ["endpoint", "request", "response"],
"microservices": ["services", "scalable"],

# ================= DEVOPS =================
"docker": ["container", "image"],
"kubernetes": ["cluster", "pod"],
"ci/cd": ["pipeline", "deploy"],
"cloud": ["aws", "azure"],

# ================= ANALYST =================
"sql": ["query", "select", "join"],
"data analysis": ["cleaning", "processing"],
"visualization": ["chart", "dashboard"],

# ================= MANAGERIAL =================
"agile": ["sprint", "scrum"],
"project": ["timeline", "planning"],
"product": ["roadmap", "feature"]
}


# ================= QUESTION TYPE DETECTION =================

def detect_question_type(question):

    q = question.lower()

    if "tell me about yourself" in q or "background" in q:
        return "intro"

    if "why" in q or "motivation" in q:
        return "hr"

    if "project" in q or "experience" in q:
        return "experience"

    if "explain" in q or "what is" in q:
        return "technical"

    return "general"


# ================= KEYWORD DETECTION =================

def detect_keywords(question):
    question = question.lower()

    for concept, words in QUESTION_KEYWORDS.items():
        if concept in question:
            return words, concept

    return ["concept", "example"], "general"


# ================= SINGLE ANSWER EVALUATION =================

def evaluate_answer(question, answer):

    question_lower = question.lower()
    answer_lower = answer.lower()

    q_type = detect_question_type(question_lower)

    keywords, concept = detect_keywords(question_lower)

    matched = [word for word in keywords if word in answer_lower]
    missing = [word for word in keywords if word not in answer_lower]

    # 🔹 BASIC METRICS
    word_count = len(answer_lower.split())
    has_example = ("example" in answer_lower or "project" in answer_lower)

    # 🔥 CONTEXT-AWARE SCORING

    # INTRO QUESTIONS (tell me about yourself)
    if q_type == "intro":

        if word_count < 8:
            level = "weak"
            score = 30
            missing = ["background", "skills"]

        elif word_count < 20:
            level = "average"
            score = 55
            missing = ["skills"]

        else:
            level = "strong"
            score = 80
            missing = []

    # HR QUESTIONS
    elif q_type == "hr":

        if word_count < 8:
            level = "weak"
            score = 35
            missing = ["clear reason"]

        elif "because" not in answer_lower:
            level = "average"
            score = 60
            missing = ["justification"]

        else:
            level = "strong"
            score = 80
            missing = []

    # EXPERIENCE QUESTIONS
    elif q_type == "experience":

        if not has_example:
            level = "weak"
            score = 40
            missing = ["real project example"]

        elif word_count < 15:
            level = "average"
            score = 65
            missing = ["details"]

        else:
            level = "strong"
            score = 85
            missing = []

    # TECHNICAL QUESTIONS
    elif q_type == "technical":

        keyword_score = len(matched) / len(keywords)
        length_score = min(word_count / 30, 1)
        depth_score = 1 if has_example else 0.5

        score = int((keyword_score * 50) + (length_score * 30) + (depth_score * 20))

        if score < 40:
            level = "weak"
        elif score < 75:
            level = "average"
        else:
            level = "strong"

    # GENERAL
    else:

        if word_count < 6:
            level = "weak"
            score = 30
        elif word_count < 15:
            level = "average"
            score = 55
        else:
            level = "strong"
            score = 75

    return {
        "level": level,
        "missing": missing,
        "score": score,
        "concept": concept,
        "has_example": has_example,
        "question_type": q_type
    }


# ================= FOLLOW-UP GENERATION =================

def generate_followup(question, missing):

    q_type = detect_question_type(question)

    # INTRO
    if q_type == "intro":
        return "Can you tell me more about your background, skills, and what you're currently doing?"

    # HR
    if q_type == "hr":
        return "Can you explain your motivation in more detail?"

    # EXPERIENCE
    if q_type == "experience":
        return "Can you describe a real project or situation where you applied this?"

    # TECHNICAL
    if q_type == "technical":
        if missing:
            return f"You didn’t mention {', '.join(missing[:2])}. Can you explain them?"
        return "Can you explain this with a real-world example?"

    # GENERAL
    return "Can you elaborate more on your answer?"


# ================= FULL INTERVIEW EVALUATION =================

def evaluate_answers(questions, answers):

    total_score = 0

    strengths = []
    weaknesses = []
    detailed_feedback = []

    skill_scores = {}
    example_count = 0

    for q, a in zip(questions, answers):

        result = evaluate_answer(q, a)

        total_score += result["score"]

        concept = result["concept"]

        if concept not in skill_scores:
            skill_scores[concept] = []

        skill_scores[concept].append(result["score"])

        if result["has_example"]:
            example_count += 1

        if result["level"] == "strong":
            strengths.append(q)
        else:
            weaknesses.append(q)

        detailed_feedback.append({
            "question": q,
            "level": result["level"],
            "score": result["score"],
            "type": result["question_type"]
        })

    final_score = int(total_score / len(answers)) if answers else 0

    skill_summary = {
        skill: int(sum(scores)/len(scores))
        for skill, scores in skill_scores.items()
    }

    communication = "Good" if example_count > len(answers)/2 else "Needs Improvement"

    if final_score < 40:
        performance = "Beginner"
    elif final_score < 75:
        performance = "Intermediate"
    else:
        performance = "Strong"

    suggestions = []

    if final_score < 50:
        suggestions.append("Focus on improving basic understanding and clarity")

    if example_count < len(answers)//2:
        suggestions.append("Include more real-world examples in answers")

    if len(weaknesses) > len(strengths):
        suggestions.append("Revise key topics and practice structured answers")

    if not suggestions:
        suggestions.append("Great job! Try advanced-level questions next")

    return {
        "score": final_score,
        "performance": performance,
        "communication": communication,
        "strengths": strengths,
        "weaknesses": weaknesses,
        "skills": skill_summary,
        "details": detailed_feedback,
        "suggestions": suggestions
    }