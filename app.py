from flask import Flask, request, jsonify, render_template
from database import (
    create_tables,
    save_session,
    save_skills,
    save_roadmap,
    get_session,
    get_skills,
    get_roadmap,
    get_all_sessions
)

app = Flask(__name__)

create_tables()

# ─────────────────────────────────────────────
# MOCK AI FUNCTIONS
# ─────────────────────────────────────────────

def mock_extract_skills(jd_text):
    return [
        {"name": "Python", "category": "required", "in_resume": False},
        {"name": "Java", "category": "required", "in_resume": False},
        {"name": "Data Structures & Algorithms", "category": "required", "in_resume": False},
        {"name": "OOP Concepts", "category": "required", "in_resume": False},
        {"name": "SDLC", "category": "required", "in_resume": False},
        {"name": "Problem Solving", "category": "required", "in_resume": False},
        {"name": "HTML/CSS/JavaScript", "category": "preferred", "in_resume": False},
        {"name": "SQL/NoSQL Databases", "category": "preferred", "in_resume": False},
        {"name": "Git", "category": "preferred", "in_resume": False},
        {"name": "REST APIs", "category": "preferred", "in_resume": False},
        {"name": "Flask", "category": "preferred", "in_resume": False},
        {"name": "Cloud Platforms", "category": "preferred", "in_resume": False},
    ]

def mock_find_gaps(skills, resume_text):
    resume_lower = resume_text.lower()
    skill_map = {
        "python": "Python",
        "java": "Java",
        "data structures": "Data Structures & Algorithms",
        "oop": "OOP Concepts",
        "sdlc": "SDLC",
        "problem solving": "Problem Solving",
        "html": "HTML/CSS/JavaScript",
        "sql": "SQL/NoSQL Databases",
        "git": "Git",
        "rest": "REST APIs",
        "flask": "Flask",
        "cloud": "Cloud Platforms",
    }
    updated = []
    for skill in skills:
        found = False
        for keyword, name in skill_map.items():
            if skill["name"] == name and keyword in resume_lower:
                found = True
                break
        updated.append({
            "name": skill["name"],
            "category": skill["category"],
            "in_resume": found
        })
    return updated

def mock_generate_roadmap(gaps):
    roadmap_map = {
        "Data Structures & Algorithms": {
            "topic": "Learn Data Structures & Algorithms",
            "priority": "high",
            "resource": "www.geeksforgeeks.org/data-structures"
        },
        "OOP Concepts": {
            "topic": "Master OOP — Encapsulation, Inheritance, Polymorphism, Abstraction",
            "priority": "high",
            "resource": "www.geeksforgeeks.org/object-oriented-programming-oops-concept-in-java"
        },
        "SDLC": {
            "topic": "Understand SDLC phases with real project examples",
            "priority": "high",
            "resource": "www.tutorialspoint.com/sdlc/index.htm"
        },
        "Python": {
            "topic": "Python fundamentals — functions, OOP, file handling",
            "priority": "high",
            "resource": "www.python.org/about/gettingstarted"
        },
        "Java": {
            "topic": "Java basics — syntax, OOP, collections",
            "priority": "medium",
            "resource": "www.w3schools.com/java"
        },
        "HTML/CSS/JavaScript": {
            "topic": "Web fundamentals — HTML structure, CSS styling, JS logic",
            "priority": "medium",
            "resource": "www.w3schools.com/html"
        },
        "SQL/NoSQL Databases": {
            "topic": "SQL queries, joins, and NoSQL basics with MongoDB",
            "priority": "medium",
            "resource": "www.w3schools.com/sql"
        },
        "Git": {
            "topic": "Git basics — init, add, commit, push, branching",
            "priority": "medium",
            "resource": "www.git-scm.com/doc"
        },
        "REST APIs": {
            "topic": "REST API concepts — GET, POST, status codes, JSON",
            "priority": "medium",
            "resource": "www.restfulapi.net"
        },
        "Flask": {
            "topic": "Flask — routes, templates, REST API building",
            "priority": "low",
            "resource": "flask.palletsprojects.com/en/stable/quickstart"
        },
        "Cloud Platforms": {
            "topic": "Cloud basics — AWS or GCP free tier intro",
            "priority": "low",
            "resource": "aws.amazon.com/getting-started"
        },
        "Problem Solving": {
            "topic": "Practice problem solving — arrays, strings, hashmaps",
            "priority": "high",
            "resource": "www.leetcode.com/problemset"
        },
    }
    roadmap = []
    for gap in gaps:
        if gap["name"] in roadmap_map:
            roadmap.append(roadmap_map[gap["name"]])
        else:
            roadmap.append({
                "topic": f"Study {gap['name']}",
                "priority": "medium",
                "resource": f"www.google.com/search?q={gap['name'].replace(' ', '+')}"
            })
    return roadmap


# ─────────────────────────────────────────────
# HOME PAGE
# ─────────────────────────────────────────────
@app.route('/')
def index():
    return render_template('index.html')


# ─────────────────────────────────────────────
# ANALYZE JOB DESCRIPTION
# ─────────────────────────────────────────────
@app.route('/api/analyze', methods=['POST'])
def analyze():
    try:
        data = request.get_json()
        jd_text = data.get('jd_text')

        if not jd_text:
            return jsonify({'error': 'No job description provided'}), 400

        session_id = save_session(jd_text)
        skills = mock_extract_skills(jd_text)
        save_skills(session_id, skills)

        return jsonify({
            'session_id': session_id,
            'skills': skills
        })

    except Exception as e:
        print("ERROR IN /api/analyze:", e)
        return jsonify({'error': str(e)}), 500


# ─────────────────────────────────────────────
# COMPARE RESUME + GENERATE ROADMAP
# ─────────────────────────────────────────────
@app.route('/api/compare', methods=['POST'])
def compare():
    try:
        data = request.get_json()
        session_id = data.get('session_id')
        resume_text = data.get('resume_text')

        if not session_id or not resume_text:
            return jsonify({'error': 'Missing session_id or resume_text'}), 400

        skills_rows = get_skills(session_id)
        skills = [{'name': s['skill_name'], 'category': s['category'], 'in_resume': s['in_resume']} for s in skills_rows]

        updated_skills = mock_find_gaps(skills, resume_text)
        save_skills(session_id, updated_skills)

        gaps = [s for s in updated_skills if not s['in_resume']]

        roadmap = mock_generate_roadmap(gaps)
        save_roadmap(session_id, roadmap)

        return jsonify({
            'session_id': session_id,
            'updated_skills': updated_skills,
            'gaps': gaps,
            'roadmap': roadmap
        })

    except Exception as e:
        print("ERROR IN /api/compare:", e)
        return jsonify({'error': str(e)}), 500


# ─────────────────────────────────────────────
# GET ALL SESSIONS
# ─────────────────────────────────────────────
@app.route('/api/sessions', methods=['GET'])
def sessions():
    try:
        all_sessions = get_all_sessions()
        sessions_list = [{'id': s['id'], 'created_at': s['created_at']} for s in all_sessions]
        return jsonify({'sessions': sessions_list})

    except Exception as e:
        print("ERROR IN /api/sessions:", e)
        return jsonify({'error': str(e)}), 500


# ─────────────────────────────────────────────
# GET ONE SESSION
# ─────────────────────────────────────────────
@app.route('/api/session/<int:session_id>', methods=['GET'])
def session_detail(session_id):
    try:
        session = get_session(session_id)
        skills = get_skills(session_id)
        roadmap = get_roadmap(session_id)

        skills_list = [{'name': s['skill_name'], 'category': s['category'], 'in_resume': s['in_resume']} for s in skills]
        roadmap_list = [{'topic': r['topic'], 'priority': r['priority'], 'resource': r['resource']} for r in roadmap]

        return jsonify({
            'session_id': session_id,
            'skills': skills_list,
            'roadmap': roadmap_list
        })

    except Exception as e:
        print("ERROR IN /api/session:", e)
        return jsonify({'error': str(e)}), 500


# ─────────────────────────────────────────────
# RUN APP
# ─────────────────────────────────────────────
if __name__ == '__main__':
    app.run(debug=False)