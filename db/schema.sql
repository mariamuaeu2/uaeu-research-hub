CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    username TEXT UNIQUE NOT NULL,
    full_name TEXT NOT NULL,
    role TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS student_profiles (
    user_id INTEGER PRIMARY KEY,
    major TEXT,
    academic_standing TEXT,
    gpa DOUBLE PRECISION,
    skills_json TEXT,
    research_interests_json TEXT,
    experience TEXT,
    CONSTRAINT fk_student_user FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS faculty_profiles (
    user_id INTEGER PRIMARY KEY,
    research_interests_json TEXT,
    expertise_json TEXT,
    ongoing_projects_json TEXT,
    past_projects_json TEXT,
    publications_json TEXT,
    supervision_capacity TEXT,
    CONSTRAINT fk_faculty_user FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS profile_documents (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL,
    doc_type TEXT NOT NULL,
    file_name TEXT NOT NULL,
    mime_type TEXT,
    file_bytes BYTEA,
    UNIQUE(user_id, doc_type),
    CONSTRAINT fk_document_user FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS projects (
    id TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    program_type TEXT,
    department TEXT,
    research_centre TEXT,
    funding_type TEXT,
    paid INTEGER NOT NULL DEFAULT 0,
    faculty_owner TEXT NOT NULL,
    faculty_name TEXT NOT NULL,
    abstract TEXT,
    skills_json TEXT,
    qualifications TEXT,
    duration TEXT,
    timeline TEXT,
    capacity INTEGER,
    status TEXT,
    deliverables_json TEXT
);

CREATE TABLE IF NOT EXISTS milestones (
    id SERIAL PRIMARY KEY,
    project_id TEXT NOT NULL,
    name TEXT NOT NULL,
    due TEXT,
    status TEXT,
    CONSTRAINT fk_milestone_project FOREIGN KEY(project_id) REFERENCES projects(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS applications (
    application_id TEXT PRIMARY KEY,
    project_id TEXT NOT NULL,
    project_title TEXT NOT NULL,
    student_username TEXT NOT NULL,
    student_name TEXT NOT NULL,
    faculty_username TEXT NOT NULL,
    status TEXT NOT NULL,
    submitted_at TEXT NOT NULL,
    compatibility_percentage INTEGER,
    CONSTRAINT fk_application_project FOREIGN KEY(project_id) REFERENCES projects(id) ON DELETE CASCADE,
    CONSTRAINT fk_application_student FOREIGN KEY(student_username) REFERENCES users(username) ON DELETE CASCADE,
    CONSTRAINT fk_application_faculty FOREIGN KEY(faculty_username) REFERENCES users(username) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS announcements (
    id SERIAL PRIMARY KEY,
    title TEXT NOT NULL,
    body TEXT NOT NULL,
    date TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS impact_metrics (
    metric_key TEXT PRIMARY KEY,
    metric_value INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS research_ideas (
    id SERIAL PRIMARY KEY,
    student_username TEXT NOT NULL,
    title TEXT NOT NULL,
    summary TEXT NOT NULL,
    status TEXT NOT NULL,
    faculty_notes TEXT,
    CONSTRAINT fk_idea_student FOREIGN KEY(student_username) REFERENCES users(username) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS chats (
    id TEXT PRIMARY KEY,
    chat_type TEXT NOT NULL,
    name TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS chat_members (
    id SERIAL PRIMARY KEY,
    chat_id TEXT NOT NULL,
    username TEXT NOT NULL,
    CONSTRAINT fk_chat_member_chat FOREIGN KEY(chat_id) REFERENCES chats(id) ON DELETE CASCADE,
    CONSTRAINT fk_chat_member_user FOREIGN KEY(username) REFERENCES users(username) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS messages (
    id SERIAL PRIMARY KEY,
    chat_id TEXT NOT NULL,
    sender_username TEXT NOT NULL,
    message_text TEXT,
    timestamp TEXT NOT NULL,
    attachment_name TEXT,
    attachment_mime TEXT,
    attachment_bytes BYTEA,
    CONSTRAINT fk_message_chat FOREIGN KEY(chat_id) REFERENCES chats(id) ON DELETE CASCADE,
    CONSTRAINT fk_message_user FOREIGN KEY(sender_username) REFERENCES users(username) ON DELETE CASCADE
);
