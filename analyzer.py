from google import genai
import json
import time


class JDAnalyzer:

    def __init__(self, jd_text):
        self.jd_text = jd_text
        self._skills = []

    def extract_skills(self, api_key):

        client = genai.Client(api_key=api_key)

        prompt = f"""
Extract all required and preferred skills from this job description.

Return ONLY valid JSON in this exact format:

[
  {{
    "name": "Python",
    "category": "required",
    "in_resume": false
  }}
]

Job Description:
{self.jd_text}
"""
        time.sleep(20)
        response = client.models.generate_content(
            model="gemini-2.0-flash",
            contents=prompt
        )

        response_text = response.text.strip()
        response_text = response_text.replace("```json", "")
        response_text = response_text.replace("```", "")
        response_text = response_text.strip()

        self._skills = json.loads(response_text)

        return self._skills

    def get_skills(self):
        return self._skills


class ResumeParser:

    def __init__(self, resume_text):
        self.resume_text = resume_text

    def find_gaps(self, skills, api_key):

        client = genai.Client(api_key=api_key)

        skills_list = json.dumps(skills)

        prompt = f"""
Compare this resume against these skills.

For each skill:
- set in_resume to true if found
- set in_resume to false if missing

Return ONLY valid JSON.

Skills:
{skills_list}

Resume:
{self.resume_text}
"""
        time.sleep(20)
        response = client.models.generate_content(
            model="gemini-2.0-flash",
            contents=prompt
        )

        response_text = response.text.strip()
        response_text = response_text.replace("```json", "")
        response_text = response_text.replace("```", "")
        response_text = response_text.strip()

        updated_skills = json.loads(response_text)

        return updated_skills


class RoadmapGenerator:

    def __init__(self, gaps):
        self.gaps = gaps

    def generate(self, api_key):

        client = genai.Client(api_key=api_key)

        gaps_list = json.dumps(self.gaps)

        prompt = f"""
Generate a study roadmap for these skill gaps.

Return ONLY valid JSON in this exact format:

[
  {{
    "topic": "Learn Docker Basics",
    "priority": "high",
    "resource": "www.docker.com"
  }}
]

Skill Gaps:
{gaps_list}
"""
        time.sleep(20)
        response = client.models.generate_content(
            model="gemini-2.0-flash",
            contents=prompt
        )

        response_text = response.text.strip()
        response_text = response_text.replace("```json", "")
        response_text = response_text.replace("```", "")
        response_text = response_text.strip()

        roadmap = json.loads(response_text)

        return roadmap


# Inheritance + Polymorphism example
class EnhancedAnalyzer(JDAnalyzer):

    def __init__(self, jd_text, company_name):
        super().__init__(jd_text)
        self.company_name = company_name

    def extract_skills(self, api_key):

        client = genai.Client(api_key=api_key)

        prompt = f"""
Extract skills from this job description at {self.company_name}.

Return ONLY valid JSON in this exact format:

[
  {{
    "name": "Python",
    "category": "required",
    "in_resume": false
  }}
]

Job Description:
{self.jd_text}
"""
        time.sleep(20)
        response = client.models.generate_content(
            model="gemini-2.0-flash",
            contents=prompt
        )

        response_text = response.text.strip()
        response_text = response_text.replace("```json", "")
        response_text = response_text.replace("```", "")
        response_text = response_text.strip()

        self._skills = json.loads(response_text)

        return self._skills