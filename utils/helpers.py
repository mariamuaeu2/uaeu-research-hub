import streamlit as st
import pandas as pd
from db.api import list_users, list_projects, create_application, list_applications, update_application_status as db_update_application_status


def tag_html(items):
    return ''.join([f"<span class='badge'>{item}</span>" for item in items])


def info_card(label, value, caption=''):
    st.markdown(
        f"""
        <div class='metric-card'>
            <div class='mini-label'>{label}</div>
            <div class='big-number'>{value}</div>
            <div class='muted'>{caption}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def project_match_percentage(project, profile):
    score = 55
    project_skills = {s.lower() for s in project.get('skills', [])}
    student_skills = {s.lower() for s in profile.get('skills', [])}
    overlap = len(project_skills & student_skills)
    score += min(overlap * 8, 24)
    if profile.get('major', '').lower() in project.get('department', '').lower():
        score += 6
    if any(term.lower() in project.get('abstract', '').lower() for term in profile.get('research_interests', [])):
        score += 7
    return min(score, 98)


def find_user_name(username):
    users = list_users()
    return users.get(username, {}).get('name', username)


def add_application(project_id, student_username):
    project = next((p for p in list_projects() if p['id'] == project_id), None)
    if not project:
        return False, 'Project not found.'
    profile = st.session_state.get('student_profile', {})
    match = project_match_percentage(project, profile)
    return create_application(project_id, student_username, find_user_name(student_username), project['faculty_owner'], match)


def applications_df(for_role, username=None):
    rows = []
    for app in list_applications(for_role, username):
        rows.append({
            'Application ID': app['application_id'],
            'Project': app['project_title'],
            'Student': app['student_name'],
            'Status': app['status'],
            'Submitted': app['submitted_at'],
        })
    return pd.DataFrame(rows)


def update_application_status(application_id, new_status):
    db_update_application_status(application_id, new_status)
    return True
