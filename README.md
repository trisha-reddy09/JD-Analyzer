# JD Analyzer

A web app that analyzes job descriptions, compares them against your resume, 
and generates a personalized study roadmap.

## Tech Stack
- Python, Flask (REST API backend)
- SQLite (database)
- HTML, CSS, JavaScript (frontend)
- Anthropic Claude API (AI integration)

## How to run
1. Clone the repo
2. Create a virtual environment: `python -m venv venv`
3. Activate it: `venv\Scripts\activate`
4. Install dependencies: `pip install flask anthropic python-docx`
5. Add your Anthropic API key in `app.py`
6. Run: `python app.py`
7. Open: http://127.0.0.1:5000
8. DEPLOYED AT: jd-analyzer-txmt.onrender.com

## Features
- Extracts required and preferred skills from any JD
- Compares skills against your resume to find gaps
- Generates a prioritized study roadmap with resources
- Saves all sessions to SQLite database
- REST API with 5 endpoints

## OOP Concepts used
- Encapsulation: JDAnalyzer hides skill extraction logic
- Abstraction: frontend calls /api/analyze without knowing AI logic
- Inheritance: EnhancedAnalyzer extends JDAnalyzer
- Polymorphism: EnhancedAnalyzer overrides extract_skills()
