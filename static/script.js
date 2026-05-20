let currentSessionId = null;

async function analyzeJD() {
    const jdText = document.getElementById('jd-input').value;

    if (!jdText) {
        alert('Please paste a job description first');
        return;
    }

    // Show loading state
    document.getElementById('skills-output').innerHTML = '<p class="loading">Extracting skills...</p>';
    document.getElementById('skills-section').classList.remove('hidden');

    try {
        const response = await fetch('/api/analyze', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ jd_text: jdText })
        });

        const data = await response.json();
        currentSessionId = data.session_id;
        displaySkills(data.skills);

    } catch (error) {
        document.getElementById('skills-output').innerHTML = '<p>Something went wrong. Try again.</p>';
    }
}

function displaySkills(skills) {
    const container = document.getElementById('skills-output');
    container.innerHTML = '';

    skills.forEach(skill => {
        const tag = document.createElement('span');
        tag.className = `skill-tag ${skill.category}`;
        tag.textContent = skill.name;
        container.appendChild(tag);
    });
}

async function compareResume() {
    const resumeText = document.getElementById('resume-input').value;

    if (!resumeText) {
        alert('Please paste your resume first');
        return;
    }

    if (!currentSessionId) {
        alert('Please analyze a JD first');
        return;
    }

    document.getElementById('gaps-output').innerHTML = '<p class="loading">Analyzing your resume...</p>';
    document.getElementById('roadmap-output').innerHTML = '<p class="loading">Generating roadmap...</p>';
    document.getElementById('roadmap-section').classList.remove('hidden');

    try {
        const response = await fetch('/api/compare', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                session_id: currentSessionId,
                resume_text: resumeText
            })
        });

        const data = await response.json();
        displayGaps(data.gaps);
        displayRoadmap(data.roadmap);

    } catch (error) {
        document.getElementById('gaps-output').innerHTML = '<p>Something went wrong. Try again.</p>';
    }
}

function displayGaps(gaps) {
    const container = document.getElementById('gaps-output');
    container.innerHTML = '';

    if (gaps.length === 0) {
        container.innerHTML = '<p style="color: green">No gaps found — your resume matches well!</p>';
        return;
    }

    gaps.forEach(gap => {
        const div = document.createElement('div');
        div.className = 'gap-item';
        div.textContent = gap.name;
        container.appendChild(div);
    });
}

function displayRoadmap(roadmap) {
    const container = document.getElementById('roadmap-output');
    container.innerHTML = '';

    roadmap.forEach(item => {
        const div = document.createElement('div');
        div.className = 'roadmap-item';
        div.innerHTML = `
            <strong>${item.topic}</strong>
            <span class="priority-${item.priority}"> — ${item.priority} priority</span>
            <br>
            <a href="https://${item.resource}" target="_blank">${item.resource}</a>
        `;
        container.appendChild(div);
    });
}

async function loadSessions() {
    const container = document.getElementById('sessions-output');
    container.innerHTML = '<p class="loading">Loading...</p>';

    try {
        const response = await fetch('/api/sessions');
        const data = await response.json();

        container.innerHTML = '';
        data.sessions.forEach(session => {
            const div = document.createElement('div');
            div.className = 'session-item';
            div.textContent = `Session #${session.id} — ${session.created_at}`;
            container.appendChild(div);
        });

    } catch (error) {
        container.innerHTML = '<p>Could not load sessions.</p>';
    }
}