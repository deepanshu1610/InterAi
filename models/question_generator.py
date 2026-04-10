import random

# ================= ROLE TYPES =================

CODING_ROLES = [
    "Java Developer",
    "Frontend Developer",
    "Backend Developer",
    "DevOps Engineer"
]

# ================= ROLE QUESTION BANK =================

ROLE_QUESTIONS = {

# ================= DEVELOPERS =================
"Java Developer": {
    "technical": [
        "Can you explain OOP principles in Java with examples?",
        "How does polymorphism work in real-world applications?",
        "Can you explain how JDBC works?",
        "What are the advantages of ArrayList over arrays?",
        "What is the difference between JDK, JRE, and JVM?"
    ],
    "advanced": [
        "How does multithreading improve performance?",
        "Explain garbage collection in Java.",
        "How would you design a scalable Java system?",
        "Which design patterns have you used?",
        "How do you optimize a Java application?"
    ],
    "coding": [
        "Write a Java program to reverse a string.",
        "Write a function to find the factorial of a number.",
        "Find the largest element in an array.",
        "Write a program to check if a number is prime."
    ]
},

"Frontend Developer": {
    "technical": [
        "How do HTML, CSS and JavaScript work together?",
        "What is DOM and how do you manipulate it?",
        "Explain GET vs POST with examples.",
        "How does JavaScript handle events?",
        "What is responsive design?"
    ],
    "advanced": [
        "How does React Virtual DOM work?",
        "Explain component lifecycle.",
        "How do you optimize frontend performance?",
        "How do you manage state in applications?",
        "How do you handle API integration?"
    ],
    "coding": [
        "Create a simple form validation using JavaScript.",
        "Write a function to debounce user input.",
        "Build a responsive navbar using CSS.",
        "Write a JavaScript function to flatten an array."
    ]
},

"Backend Developer": {
    "technical": [
        "What happens when a client sends a request to a server?",
        "Explain REST API with an example.",
        "How do databases store data?",
        "What is authentication?",
        "Difference between SQL and NoSQL?"
    ],
    "advanced": [
        "How would you design a scalable backend?",
        "Explain microservices architecture.",
        "How do you implement caching?",
        "How do you secure APIs?",
        "How does load balancing work?"
    ],
    "coding": [
        "Design a REST API for a todo application.",
        "Write a function to handle user authentication.",
        "Implement pagination in an API.",
        "Write a query to fetch top 5 records."
    ]
},

# ================= DEVOPS =================
"DevOps Engineer": {
    "technical": [
        "What is DevOps?",
        "Explain CI/CD.",
        "What is Docker?",
        "What is Git?",
        "What is cloud computing?"
    ],
    "advanced": [
        "Explain CI/CD pipeline in detail.",
        "What is Kubernetes?",
        "How do you manage deployments?",
        "What is Infrastructure as Code?",
        "How do you monitor systems?"
    ],
    "coding": [
        "Write a Dockerfile for a simple app.",
        "Write a script to automate deployment.",
        "Create a CI/CD pipeline flow.",
        "Write a bash script to monitor CPU usage."
    ]
},

# ================= ANALYST =================
"Data Analyst": {
    "technical": [
        "What is data analysis?",
        "How do you write SQL queries?",
        "What is data cleaning?",
        "How do you visualize data?",
        "What is Excel used for?"
    ],
    "advanced": [
        "Explain ETL process.",
        "How do you handle missing data?",
        "How do you design dashboards?",
        "What tools have you used?",
        "Explain statistical analysis."
    ]
},

"Business Analyst": {
    "technical": [
        "What is business analysis?",
        "How do you gather requirements?",
        "What is SWOT analysis?",
        "What documentation do you create?",
        "How do you communicate with stakeholders?"
    ],
    "advanced": [
        "Explain Agile methodology.",
        "How do you manage stakeholders?",
        "How do you handle conflicts?",
        "How do you prioritize requirements?",
        "Explain business process modeling."
    ]
},

# ================= MANAGERIAL =================
"Project Manager": {
    "technical": [
        "What is project management?",
        "Explain SDLC.",
        "What is Agile?",
        "What is Scrum?",
        "How do teams coordinate?"
    ],
    "advanced": [
        "How do you manage timelines?",
        "How do you handle risks?",
        "Explain sprint planning.",
        "How do you resolve conflicts?",
        "What tools do you use?"
    ]
},

"Product Manager": {
    "technical": [
        "What is product management?",
        "What is MVP?",
        "What is roadmap?",
        "How do you do user research?",
        "What is product lifecycle?"
    ],
    "advanced": [
        "How do you prioritize features?",
        "Explain A/B testing.",
        "How do you measure success?",
        "What is product-market fit?",
        "How do you handle feedback?"
    ]
}

}


# ================= COMMON QUESTIONS =================

INTRO_QUESTIONS = [
    "Can you briefly introduce yourself?",
    "Tell me about your background."
]

BEHAVIORAL_QUESTIONS = [
    "Tell me about a challenge you faced and how you handled it.",
    "How do you manage tight deadlines?",
    "Describe a time you worked in a team."
]

SCENARIO_QUESTIONS = [
    "What would you do if a production issue occurs?",
    "How would you handle changing requirements?",
    "What would you do if your deadline is at risk?"
]

CLOSING_QUESTIONS = [
    "Do you have any questions for me?",
    "Why should we hire you?"
]


# ================= HELPERS =================

def normalize_level(level):
    level = level.lower()
    return "technical" if "fresher" in level else "advanced"


def is_coding_role(role):
    return role in CODING_ROLES


# ================= MAIN GENERATOR =================

def generate_questions(role, level, skills):

    questions = []

    level = normalize_level(level)

    role_data = ROLE_QUESTIONS.get(role, {})

    # 1️⃣ INTRO
    questions.append(random.choice(INTRO_QUESTIONS))

    # 2️⃣ RESUME BASED
    for skill in skills[:2]:
        questions.append(
            f"You mentioned {skill} in your resume. Can you explain your experience with it?"
        )

    # 3️⃣ TECHNICAL
    tech_questions = role_data.get(level, [])
    if tech_questions:
        questions.extend(random.sample(tech_questions, min(2, len(tech_questions))))

    # 4️⃣ CODING (only if role supports it)
    if is_coding_role(role):
        coding_qs = role_data.get("coding", [])
        if coding_qs:
            questions.append(random.choice(coding_qs))

    # 5️⃣ SCENARIO
    questions.append(random.choice(SCENARIO_QUESTIONS))

    # 6️⃣ BEHAVIORAL
    questions.append(random.choice(BEHAVIORAL_QUESTIONS))

    # 7️⃣ CLOSING
    questions.append(random.choice(CLOSING_QUESTIONS))

    return questions[:7]