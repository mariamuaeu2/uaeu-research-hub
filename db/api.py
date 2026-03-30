import json
from datetime import datetime
from pathlib import Path
from typing import Any

from db.connection import DATABASE_URL, get_connection
from utils.data import clone_initial_state


def _loads(value, default):
    if value is None:
        return default
    return json.loads(value)


def _dumps(value):
    return json.dumps(value, ensure_ascii=False)


def ensure_db():
    init_db()
    conn = get_connection()
    try:
        row = conn.execute('SELECT COUNT(*) AS count FROM users').fetchone()
        if row['count'] == 0:
            seed_db()
    finally:
        conn.close()


def init_db():
    conn = get_connection()
    schema = (Path(__file__).resolve().parent / 'schema.sql').read_text(encoding='utf-8')
    conn.executescript(schema)
    conn.commit()
    conn.close()


def reset_db():
    conn = get_connection()
    conn.executescript('''
    DROP TABLE IF EXISTS messages CASCADE;
    DROP TABLE IF EXISTS chat_members CASCADE;
    DROP TABLE IF EXISTS chats CASCADE;
    DROP TABLE IF EXISTS research_ideas CASCADE;
    DROP TABLE IF EXISTS impact_metrics CASCADE;
    DROP TABLE IF EXISTS announcements CASCADE;
    DROP TABLE IF EXISTS applications CASCADE;
    DROP TABLE IF EXISTS milestones CASCADE;
    DROP TABLE IF EXISTS projects CASCADE;
    DROP TABLE IF EXISTS profile_documents CASCADE;
    DROP TABLE IF EXISTS faculty_profiles CASCADE;
    DROP TABLE IF EXISTS student_profiles CASCADE;
    DROP TABLE IF EXISTS users CASCADE;
    ''')
    conn.commit()
    conn.close()
    init_db()
    seed_db()


def seed_db():
    data = clone_initial_state()
    conn = get_connection()
    cur = conn.cursor()

    for username, user in data['users'].items():
        cur.execute(
            'INSERT INTO users (username, full_name, role) VALUES (%s, %s, %s)',
            (username, user['name'], user['role'])
        )

    for username, profile in data['profiles'].items():
        user_id = cur.execute('SELECT id FROM users WHERE username = %s', (username,)).fetchone()['id']
        if username.startswith('student'):
            cur.execute(
                '''INSERT INTO student_profiles
                   (user_id, major, academic_standing, gpa, skills_json, research_interests_json, experience)
                   VALUES (%s, %s, %s, %s, %s, %s, %s)''',
                (
                    user_id,
                    profile.get('major', ''),
                    profile.get('academic_standing', ''),
                    profile.get('gpa', 0),
                    _dumps(profile.get('skills', [])),
                    _dumps(profile.get('research_interests', [])),
                    profile.get('experience', ''),
                )
            )
            for doc_type in ['cv', 'transcript', 'proposal']:
                doc = profile.get(doc_type)
                if doc:
                    cur.execute(
                        '''INSERT INTO profile_documents (user_id, doc_type, file_name, mime_type, file_bytes)
                           VALUES (%s, %s, %s, %s, %s)''',
                        (user_id, doc_type, doc['name'], doc.get('type'), doc.get('bytes'))
                    )
            for idea in profile.get('idea_submissions', []):
                cur.execute(
                    '''INSERT INTO research_ideas (student_username, title, summary, status, faculty_notes)
                       VALUES (%s, %s, %s, %s, %s)''',
                    (username, idea['title'], idea['summary'], idea.get('status', 'Submitted'), idea.get('faculty_notes', ''))
                )
        if username.startswith('faculty'):
            cur.execute(
                '''INSERT INTO faculty_profiles
                   (user_id, research_interests_json, expertise_json, ongoing_projects_json, past_projects_json, publications_json, supervision_capacity)
                   VALUES (%s, %s, %s, %s, %s, %s, %s)''',
                (
                    user_id,
                    _dumps(profile.get('research_interests', [])),
                    _dumps(profile.get('expertise', [])),
                    _dumps(profile.get('ongoing_projects', [])),
                    _dumps(profile.get('past_projects', [])),
                    _dumps(profile.get('publications', [])),
                    profile.get('supervision_capacity', ''),
                )
            )

    for project in data['projects']:
        cur.execute(
            '''INSERT INTO projects
               (id, title, program_type, department, research_centre, funding_type, paid, faculty_owner, faculty_name,
                abstract, skills_json, qualifications, duration, timeline, capacity, status, deliverables_json)
               VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)''',
            (
                project['id'], project['title'], project['program_type'], project['department'], project['research_centre'],
                project['funding_type'], 1 if project['paid'] else 0, project['faculty_owner'], project['faculty_name'],
                project['abstract'], _dumps(project.get('skills', [])), project['qualifications'], project['duration'],
                project['timeline'], project['capacity'], project['status'], _dumps(project.get('deliverables', []))
            )
        )
        for milestone in project.get('milestones', []):
            cur.execute(
                'INSERT INTO milestones (project_id, name, due, status) VALUES (%s, %s, %s, %s)',
                (project['id'], milestone['name'], milestone['due'], milestone['status'])
            )

    for app in data['applications']:
                cur.execute(
            '''INSERT INTO applications
               (application_id, project_id, project_title, student_username, student_name, faculty_username, status, submitted_at, compatibility_percentage)
               VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)''',
            (
                app['application_id'], app['project_id'], app['project_title'], app['student_username'],
                app['student_name'], app['faculty_username'], app['status'], app['submitted_at'], None
            )
        )

    for ann in data['announcements']:
        cur.execute('INSERT INTO announcements (title, body, date) VALUES (%s, %s, %s)', (ann['title'], ann['body'], ann['date']))

    for key, value in data['impact'].items():
        cur.execute('INSERT INTO impact_metrics (metric_key, metric_value) VALUES (%s, %s)', (key, value))

    for chat_id, chat in data['chats'].items():
        cur.execute('INSERT INTO chats (id, chat_type, name) VALUES (%s, %s, %s)', (chat_id, chat['type'], chat['name']))
        for member in chat['participants']:
            cur.execute('INSERT INTO chat_members (chat_id, username) VALUES (%s, %s)', (chat_id, member))
        for msg in chat['messages']:
            att = msg.get('attachment') or {}
            cur.execute(
                '''INSERT INTO messages (chat_id, sender_username, message_text, timestamp, attachment_name, attachment_mime, attachment_bytes)
                   VALUES (%s, %s, %s, %s, %s, %s, %s)''',
                (chat_id, msg['sender'], msg.get('text'), msg['timestamp'], att.get('name'), att.get('type'), att.get('bytes'))
            )

    conn.commit()
    conn.close()


def get_user_by_username(username: str):
    conn = get_connection()
    row = conn.execute('SELECT username, full_name, role FROM users WHERE username = %s', (username,)).fetchone()
    conn.close()
    if not row:
        return None
    return {'username': row['username'], 'name': row['full_name'], 'role': row['role']}


def list_users():
    conn = get_connection()
    rows = conn.execute('SELECT username, full_name, role FROM users ORDER BY id').fetchall()
    conn.close()
    return {r['username']: {'username': r['username'], 'name': r['full_name'], 'role': r['role']} for r in rows}


def get_student_profile(username: str):
    conn = get_connection()
    row = conn.execute(
        '''SELECT sp.*, u.username FROM student_profiles sp
           JOIN users u ON u.id = sp.user_id WHERE u.username = %s''',
        (username,)
    ).fetchone()
    if not row:
        conn.close()
        return {}
    docs = conn.execute(
        '''SELECT doc_type, file_name, mime_type, file_bytes FROM profile_documents pd
           JOIN users u ON u.id = pd.user_id WHERE u.username = %s''', (username,)
    ).fetchall()
    conn.close()
    result = {
        'major': row['major'],
        'academic_standing': row['academic_standing'],
        'gpa': row['gpa'],
        'skills': _loads(row['skills_json'], []),
        'research_interests': _loads(row['research_interests_json'], []),
        'experience': row['experience'] or '',
    }
    for d in docs:
        result[d['doc_type']] = {'name': d['file_name'], 'type': d['mime_type'], 'bytes': d['file_bytes']}
    result['idea_submissions'] = list_research_ideas(username)
    return result


def update_student_profile(username: str, major: str, standing: str, gpa: float, skills: list[str], interests: list[str], experience: str, uploads: dict[str, Any]):
    conn = get_connection()
    user_id = conn.execute('SELECT id FROM users WHERE username = %s', (username,)).fetchone()['id']
    conn.execute(
        '''UPDATE student_profiles SET major = %s, academic_standing = %s, gpa = %s, skills_json = %s, research_interests_json = %s, experience = %s
           WHERE user_id = %s''',
        (major, standing, gpa, _dumps(skills), _dumps(interests), experience, user_id)
    )
    for doc_type, upload in uploads.items():
        if upload is None:
            continue
        conn.execute(
            '''INSERT INTO profile_documents (user_id, doc_type, file_name, mime_type, file_bytes)
               VALUES (%s, %s, %s, %s, %s)
               ON CONFLICT(user_id, doc_type) DO UPDATE SET file_name=excluded.file_name, mime_type=excluded.mime_type, file_bytes=excluded.file_bytes''',
            (user_id, doc_type, upload['name'], upload['type'], upload['bytes'])
        )
    conn.commit()
    conn.close()


def get_faculty_profile(username: str):
    conn = get_connection()
    row = conn.execute(
        '''SELECT fp.*, u.username FROM faculty_profiles fp
           JOIN users u ON u.id = fp.user_id WHERE u.username = %s''',
        (username,)
    ).fetchone()
    conn.close()
    if not row:
        return {}
    return {
        'research_interests': _loads(row['research_interests_json'], []),
        'expertise': _loads(row['expertise_json'], []),
        'ongoing_projects': _loads(row['ongoing_projects_json'], []),
        'past_projects': _loads(row['past_projects_json'], []),
        'publications': _loads(row['publications_json'], []),
        'supervision_capacity': row['supervision_capacity'] or '',
    }


def update_faculty_profile(username: str, interests: list[str], expertise: list[str], ongoing: list[str], past: list[str], publications: list[str], supervision_capacity: str):
    conn = get_connection()
    user_id = conn.execute('SELECT id FROM users WHERE username = %s', (username,)).fetchone()['id']
    conn.execute(
        '''UPDATE faculty_profiles SET research_interests_json = %s, expertise_json = %s, ongoing_projects_json = %s,
           past_projects_json = %s, publications_json = %s, supervision_capacity = %s WHERE user_id = %s''',
        (_dumps(interests), _dumps(expertise), _dumps(ongoing), _dumps(past), _dumps(publications), supervision_capacity, user_id)
    )
    conn.commit()
    conn.close()


def list_projects(faculty_owner: str | None = None, status: str | None = None):
    conn = get_connection()
    query = 'SELECT * FROM projects WHERE 1=1'
    params = []
    if faculty_owner:
        query += ' AND faculty_owner = %s'
        params.append(faculty_owner)
    if status:
        query += ' AND status = %s'
        params.append(status)
    rows = conn.execute(query + ' ORDER BY id', params).fetchall()
    projects = []
    for row in rows:
        milestones = conn.execute('SELECT id, name, due, status FROM milestones WHERE project_id = %s ORDER BY id', (row['id'],)).fetchall()
        projects.append({
            'id': row['id'], 'title': row['title'], 'program_type': row['program_type'], 'department': row['department'],
            'research_centre': row['research_centre'], 'funding_type': row['funding_type'], 'paid': bool(row['paid']),
            'faculty_owner': row['faculty_owner'], 'faculty_name': row['faculty_name'], 'abstract': row['abstract'],
            'skills': _loads(row['skills_json'], []), 'qualifications': row['qualifications'], 'duration': row['duration'],
            'timeline': row['timeline'], 'capacity': row['capacity'], 'status': row['status'],
            'deliverables': _loads(row['deliverables_json'], []),
            'milestones': [dict(m) for m in milestones],
        })
    conn.close()
    return projects


def get_project_by_id(project_id: str):
    projects = list_projects()
    return next((p for p in projects if p['id'] == project_id), None)


def _next_project_id(conn):
    row = conn.execute("SELECT id FROM projects ORDER BY id DESC LIMIT 1").fetchone()
    if not row:
        return 'P001'
    return f"P{int(row['id'][1:]) + 1:03d}"


def create_project(payload: dict[str, Any]):
    conn = get_connection()
    project_id = _next_project_id(conn)
    conn.execute(
        '''INSERT INTO projects (id, title, program_type, department, research_centre, funding_type, paid, faculty_owner, faculty_name,
           abstract, skills_json, qualifications, duration, timeline, capacity, status, deliverables_json)
           VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)''',
        (project_id, payload['title'], payload['program_type'], payload['department'], payload['research_centre'],
         payload['funding_type'], 1 if payload['funding_type'] == 'Paid' else 0, payload['faculty_owner'], payload['faculty_name'],
         payload['abstract'], _dumps(payload.get('skills', [])), payload['qualifications'], payload['duration'], payload['timeline'],
         payload['capacity'], payload['status'], _dumps(payload.get('deliverables', [])))
    )
    conn.commit()
    conn.close()
    return project_id


def update_project(project_id: str, **fields):
    allowed = {'title', 'status', 'capacity', 'timeline', 'abstract', 'qualifications'}
    updates, params = [], []
    for key, value in fields.items():
        if key not in allowed:
            continue
        updates.append(f'{key} = %s')
        params.append(value)
    if not updates:
        return
    params.append(project_id)
    conn = get_connection()
    conn.execute(f"UPDATE projects SET {', '.join(updates)} WHERE id = %s", params)
    conn.commit()
    conn.close()


def add_milestone(project_id: str, name: str, due: str, status: str):
    conn = get_connection()
    conn.execute('INSERT INTO milestones (project_id, name, due, status) VALUES (%s, %s, %s, %s)', (project_id, name, due, status))
    conn.commit()
    conn.close()


def update_milestone(milestone_id: int, name: str, due: str, status: str):
    conn = get_connection()
    conn.execute('UPDATE milestones SET name = %s, due = %s, status = %s WHERE id = %s', (name, due, status, milestone_id))
    conn.commit()
    conn.close()


def delete_milestone(milestone_id: int):
    conn = get_connection()
    conn.execute('DELETE FROM milestones WHERE id = %s', (milestone_id,))
    conn.commit()
    conn.close()


def list_applications(for_role: str | None = None, username: str | None = None):
    conn = get_connection()
    query = 'SELECT * FROM applications WHERE 1=1'
    params = []
    if for_role == 'student' and username:
        query += ' AND student_username = %s'
        params.append(username)
    if for_role == 'faculty' and username:
        query += ' AND faculty_username = %s'
        params.append(username)
    rows = conn.execute(query + ' ORDER BY application_id', params).fetchall()
    results = []
    for row in rows:
        docs = get_profile_documents(row['student_username'])
        results.append({**dict(row), 'documents': docs})
    conn.close()
    return results


def get_profile_documents(username: str):
    conn = get_connection()
    rows = conn.execute(
        '''SELECT pd.doc_type, pd.file_name, pd.mime_type, pd.file_bytes FROM profile_documents pd
           JOIN users u ON u.id = pd.user_id WHERE u.username = %s''', (username,)
    ).fetchall()
    conn.close()
    return {r['doc_type']: {'name': r['file_name'], 'type': r['mime_type'], 'bytes': r['file_bytes']} for r in rows}


def _next_application_id(conn):
    row = conn.execute('SELECT application_id FROM applications ORDER BY application_id DESC LIMIT 1').fetchone()
    if not row:
        return 'APP001'
    return f"APP{int(row['application_id'][3:]) + 1:03d}"


def create_application(project_id: str, student_username: str, student_name: str, faculty_username: str, compatibility_percentage: int):
    conn = get_connection()
    existing = conn.execute('SELECT 1 FROM applications WHERE project_id = %s AND student_username = %s', (project_id, student_username)).fetchone()
    if existing:
        conn.close()
        return False, 'You already applied to this project.'
    project = conn.execute('SELECT title FROM projects WHERE id = %s', (project_id,)).fetchone()
    if not project:
        conn.close()
        return False, 'Project not found.'
    app_id = _next_application_id(conn)
    conn.execute(
        '''INSERT INTO applications (application_id, project_id, project_title, student_username, student_name, faculty_username, status, submitted_at, compatibility_percentage)
           VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)''',
        (app_id, project_id, project['title'], student_username, student_name, faculty_username, 'Under Review', datetime.now().strftime('%Y-%m-%d %H:%M'), compatibility_percentage)
    )
    conn.commit()
    conn.close()
    return True, 'Application submitted successfully.'


def update_application_status(application_id: str, new_status: str):
    conn = get_connection()
    conn.execute('UPDATE applications SET status = %s WHERE application_id = %s', (new_status, application_id))
    conn.commit()
    conn.close()


def list_announcements():
    conn = get_connection()
    rows = conn.execute('SELECT * FROM announcements ORDER BY date DESC, id DESC').fetchall()
    conn.close()
    return [dict(r) for r in rows]


def add_announcement(title: str, body: str):
    conn = get_connection()
    conn.execute('INSERT INTO announcements (title, body, date) VALUES (%s, %s, %s)', (title, body, datetime.now().strftime('%Y-%m-%d')))
    conn.commit()
    conn.close()


def get_impact_metrics():
    conn = get_connection()
    rows = conn.execute('SELECT metric_key, metric_value FROM impact_metrics').fetchall()
    conn.close()
    return {r['metric_key']: r['metric_value'] for r in rows}


def list_research_ideas(student_username: str | None = None):
    conn = get_connection()
    if student_username:
        rows = conn.execute('SELECT * FROM research_ideas WHERE student_username = %s ORDER BY id DESC', (student_username,)).fetchall()
    else:
        rows = conn.execute('SELECT * FROM research_ideas ORDER BY id DESC').fetchall()
    conn.close()
    return [dict(r) for r in rows]


def add_research_idea(student_username: str, title: str, summary: str):
    conn = get_connection()
    conn.execute('INSERT INTO research_ideas (student_username, title, summary, status, faculty_notes) VALUES (%s, %s, %s, %s, %s)',
                 (student_username, title, summary, 'Submitted', ''))
    conn.commit()
    conn.close()


def update_research_idea(idea_id: int, status: str, faculty_notes: str):
    conn = get_connection()
    conn.execute('UPDATE research_ideas SET status = %s, faculty_notes = %s WHERE id = %s', (status, faculty_notes, idea_id))
    conn.commit()
    conn.close()


def list_chats_for_user(username: str):
    conn = get_connection()
    rows = conn.execute(
        '''SELECT c.id, c.chat_type, c.name FROM chats c
           JOIN chat_members cm ON cm.chat_id = c.id
           WHERE cm.username = %s ORDER BY c.id''', (username,)
    ).fetchall()
    chats = {}
    for row in rows:
        participants = conn.execute('SELECT username FROM chat_members WHERE chat_id = %s ORDER BY id', (row['id'],)).fetchall()
        messages = conn.execute('SELECT * FROM messages WHERE chat_id = %s ORDER BY id', (row['id'],)).fetchall()
        chats[row['id']] = {
            'type': row['chat_type'],
            'name': row['name'],
            'participants': [p['username'] for p in participants],
            'messages': [
                {
                    'sender': m['sender_username'],
                    'text': m['message_text'],
                    'timestamp': m['timestamp'],
                    'attachment': {'name': m['attachment_name'], 'type': m['attachment_mime'], 'bytes': m['attachment_bytes']} if m['attachment_name'] else None,
                }
                for m in messages
            ],
        }
    conn.close()
    return chats


def add_chat_message(chat_id: str, sender_username: str, text: str = '', attachment: dict[str, Any] | None = None):
    attachment = attachment or {}
    conn = get_connection()
    conn.execute(
        '''INSERT INTO messages (chat_id, sender_username, message_text, timestamp, attachment_name, attachment_mime, attachment_bytes)
           VALUES (%s, %s, %s, %s, %s, %s, %s)''',
        (chat_id, sender_username, text, datetime.now().strftime('%b %d, %I:%M %p'), attachment.get('name'), attachment.get('type'), attachment.get('bytes'))
    )
    conn.commit()
    conn.close()
