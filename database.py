import sqlite3

# This is the database file that will be created automatically
DATABASE = 'jd_analyzer.db'

def get_connection():
    # Connect to the SQLite database
    # SQLite is a file-based database — no separate server needed
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row  # lets us access columns by name tuple->dict 
    return conn #Return rows using column names

def create_tables():
    conn = get_connection()
    cursor = conn.cursor() #sql command runner 

    # Table 1: stores each analysis session
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            jd_text TEXT NOT NULL,
            resume_text TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # Table 2: stores skills extracted from the JD
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS skills (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id INTEGER,
            skill_name TEXT,
            category TEXT,
            in_resume BOOLEAN DEFAULT 0,
            FOREIGN KEY (session_id) REFERENCES sessions(id)
        )
    ''')

    # Table 3: stores the roadmap generated for each session
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS roadmap (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id INTEGER,
            topic TEXT,
            priority TEXT,
            resource TEXT,
            FOREIGN KEY (session_id) REFERENCES sessions(id)
        )
    ''')

    conn.commit()
    conn.close()

def save_session(jd_text, resume_text=None):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        'INSERT INTO sessions (jd_text, resume_text) VALUES (?, ?)',
        (jd_text, resume_text)
    )
    session_id = cursor.lastrowid  # get the ID of the row we just created
    conn.commit()
    conn.close()
    return session_id

def save_skills(session_id, skills):
    conn = get_connection()
    cursor = conn.cursor()
    for skill in skills:
        cursor.execute(
            'INSERT INTO skills (session_id, skill_name, category, in_resume) VALUES (?, ?, ?, ?)',
            (session_id, skill['name'], skill['category'], skill['in_resume'])
        )
    conn.commit()
    conn.close()

def save_roadmap(session_id, roadmap_items):
    conn = get_connection()
    cursor = conn.cursor()
    for item in roadmap_items:
        cursor.execute(
            'INSERT INTO roadmap (session_id, topic, priority, resource) VALUES (?, ?, ?, ?)',
            (session_id, item['topic'], item['priority'], item['resource'])
        )
    conn.commit()
    conn.close()

def get_session(session_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM sessions WHERE id = ?', (session_id,))
    session = cursor.fetchone()
    conn.close()
    return session

def get_skills(session_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM skills WHERE session_id = ?', (session_id,))
    skills = cursor.fetchall()
    conn.close()
    return skills

def get_roadmap(session_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM roadmap WHERE session_id = ?', (session_id,))
    roadmap = cursor.fetchall()
    conn.close()
    return roadmap

def get_all_sessions():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM sessions ORDER BY created_at DESC')
    sessions = cursor.fetchall()
    conn.close()
    return sessions

# This runs when you execute database.py directly
# It creates all the tables
if __name__ == '__main__':
    create_tables()
    print("Database and tables created successfully!")
