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

from analyzer import JDAnalyzer, ResumeParser, RoadmapGenerator

app = Flask(__name__)

# PUT YOUR REAL GEMINI API KEY HERE
API_KEY = "your-api-key"


# Create DB tables when app starts
create_tables()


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
            return jsonify({
                'error': 'No job description provided'
            }), 400

        # Save session
        session_id = save_session(jd_text)

        # Extract skills using AI
        analyzer = JDAnalyzer(jd_text)

        skills = analyzer.extract_skills(API_KEY)

        # Save skills in DB
        save_skills(session_id, skills)

        return jsonify({
            'session_id': session_id,
            'skills': skills
        })

    except Exception as e:
        print("ERROR IN /api/analyze:")
        print(e)

        return jsonify({
            'error': str(e)
        }), 500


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
            return jsonify({
                'error': 'Missing session_id or resume_text'
            }), 400

        # Get saved skills from DB
        skills_rows = get_skills(session_id)

        skills = []

        for s in skills_rows:
            skills.append({
                'name': s['skill_name'],
                'category': s['category'],
                'in_resume': s['in_resume']
            })

        # Compare resume
        parser = ResumeParser(resume_text)

        updated_skills = parser.find_gaps(skills, API_KEY)

        # Save updated skills
        save_skills(session_id, updated_skills)

        # Find missing skills
        gaps = []

        for skill in updated_skills:
            if not skill['in_resume']:
                gaps.append(skill)

        # Generate roadmap
        generator = RoadmapGenerator(gaps)

        roadmap = generator.generate(API_KEY)

        # Save roadmap
        save_roadmap(session_id, roadmap)

        return jsonify({
            'session_id': session_id,
            'updated_skills': updated_skills,
            'gaps': gaps,
            'roadmap': roadmap
        })

    except Exception as e:
        print("ERROR IN /api/compare:")
        print(e)

        return jsonify({
            'error': str(e)
        }), 500


# ─────────────────────────────────────────────
# GET ALL SESSIONS
# ─────────────────────────────────────────────
@app.route('/api/sessions', methods=['GET'])
def sessions():

    try:
        all_sessions = get_all_sessions()

        sessions_list = []

        for s in all_sessions:
            sessions_list.append({
                'id': s['id'],
                'created_at': s['created_at']
            })

        return jsonify({
            'sessions': sessions_list
        })

    except Exception as e:
        print("ERROR IN /api/sessions:")
        print(e)

        return jsonify({
            'error': str(e)
        }), 500


# ─────────────────────────────────────────────
# GET ONE SESSION
# ─────────────────────────────────────────────
@app.route('/api/session/<int:session_id>', methods=['GET'])
def session_detail(session_id):

    try:
        session = get_session(session_id)

        skills = get_skills(session_id)

        roadmap = get_roadmap(session_id)

        skills_list = []

        for s in skills:
            skills_list.append({
                'name': s['skill_name'],
                'category': s['category'],
                'in_resume': s['in_resume']
            })

        roadmap_list = []

        for r in roadmap:
            roadmap_list.append({
                'topic': r['topic'],
                'priority': r['priority'],
                'resource': r['resource']
            })

        return jsonify({
            'session_id': session_id,
            'skills': skills_list,
            'roadmap': roadmap_list
        })

    except Exception as e:
        print("ERROR IN /api/session:")
        print(e)

        return jsonify({
            'error': str(e)
        }), 500


# ─────────────────────────────────────────────
# RUN APP
# ─────────────────────────────────────────────
if __name__ == '__main__':
    app.run(debug=True)