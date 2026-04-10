import PyPDF2
import spacy

nlp = spacy.load("en_core_web_sm")

# common technical skills list
SKILLS_DB = [
    "python",
    "java",
    "c++",
    "javascript",
    "react",
    "node",
    "flask",
    "django",
    "mysql",
    "mongodb",
    "html",
    "css",
    "machine learning",
    "data analysis",
]

def extract_text_from_pdf(file_path):

    text = ""

    with open(file_path, "rb") as file:

        reader = PyPDF2.PdfReader(file)

        for page in reader.pages:
            text += page.extract_text()

    return text


def extract_skills(text):

    text = text.lower()

    skills_found = []

    for skill in SKILLS_DB:
        if skill in text:
            skills_found.append(skill)

    return skills_found


def analyze_resume(file_path):

    text = extract_text_from_pdf(file_path)

    skills = extract_skills(text)

    doc = nlp(text)

    entities = []

    for ent in doc.ents:
        entities.append(ent.text)

    return {
        "skills": skills,
        "entities": entities
    }