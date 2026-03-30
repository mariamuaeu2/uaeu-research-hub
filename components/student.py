import streamlit as st
import pandas as pd
from utils.helpers import info_card, project_match_percentage, add_application, applications_df, tag_html
from components.messaging import render_messenger
from db.api import get_student_profile, update_student_profile, list_projects, list_applications, add_research_idea


def render_student_dashboard():
    username = 'student1'
    profile = get_student_profile(username)
    st.session_state.student_profile = profile

    st.markdown("""
        <div class='hero-card'>
            <div style='font-size:1.45rem;font-weight:700;'>Student Interface</div>
            <div style='margin-top:6px;'>Discover research opportunities, upload profile documents once, apply faster, track progress, and collaborate in one platform.</div>
        </div>
        """, unsafe_allow_html=True)

    tabs = st.tabs(['Overview', 'Research Profile', 'Recommended Opportunities', 'Applications', 'Project Management', 'Idea Portal', 'Messaging'])

    with tabs[0]:
        c1, c2, c3, c4 = st.columns(4)
        my_apps = list_applications('student', username)
        with c1:
            info_card('Major', profile['major'], 'Student profile setting')
        with c2:
            info_card('GPA', profile['gpa'], 'Used in the matching view as a profile reference')
        with c3:
            info_card('Skills', len(profile['skills']), 'Technical and research competencies listed in the profile')
        with c4:
            info_card('My Applications', len(my_apps), 'Submitted research applications')
        open_projects = list_projects(status='Open')
        df = pd.DataFrame([{'ID': p['id'], 'Title': p['title'], 'Program': p['program_type'], 'Department': p['department'], 'Paid': 'Yes' if p['paid'] else 'No', 'Timeline': p['timeline']} for p in open_projects])
        st.markdown("<div class='section-title'>Available Research Opportunities</div>", unsafe_allow_html=True)
        st.dataframe(df, use_container_width=True, hide_index=True)

    with tabs[1]:
        st.markdown("<div class='section-title'>Research Profile</div>", unsafe_allow_html=True)
        with st.form('student_profile_form'):
            major = st.text_input('Major', value=profile['major'])
            standing = st.selectbox('Academic standing', ['Freshman', 'Sophomore', 'Junior', 'Senior'], index=['Freshman', 'Sophomore', 'Junior', 'Senior'].index(profile['academic_standing']))
            gpa = st.number_input('GPA', min_value=0.0, max_value=4.0, value=float(profile['gpa']), step=0.01)
            skills = st.text_input('Skills (comma separated)', value=', '.join(profile['skills']))
            interests = st.text_input('Research interests (comma separated)', value=', '.join(profile['research_interests']))
            experience = st.text_area('Previous research experience', value=profile['experience'], height=120)
            cv = st.file_uploader('Upload CV', key='profile_cv')
            transcript = st.file_uploader('Upload Transcript', key='profile_transcript')
            proposal = st.file_uploader('Upload Proposal / Supporting Document', key='profile_proposal')
            if st.form_submit_button('Save Profile', use_container_width=True):
                uploads = {}
                for key, file in [('cv', cv), ('transcript', transcript), ('proposal', proposal)]:
                    if file:
                        uploads[key] = {'name': file.name, 'bytes': file.getvalue(), 'type': file.type or 'application/octet-stream'}
                update_student_profile(username, major, standing, gpa, [x.strip() for x in skills.split(',') if x.strip()], [x.strip() for x in interests.split(',') if x.strip()], experience, uploads)
                st.success('Student profile updated.')
                st.rerun()
        for doc_key in ['cv', 'transcript', 'proposal']:
            doc = profile.get(doc_key)
            if doc:
                st.download_button(f"Download saved {doc_key.title()} - {doc['name']}", data=doc['bytes'], file_name=doc['name'], mime=doc['type'], key=f"saved_{doc_key}")

    with tabs[2]:
        st.markdown("<div class='section-title'>Smart Faculty and Project Recommendations</div>", unsafe_allow_html=True)
        projects = list_projects(status='Open')
        dept_filter, prog_filter, paid_filter = st.columns(3)
        selected_department = dept_filter.selectbox('Department', ['All'] + sorted({p['department'] for p in projects}))
        selected_program = prog_filter.selectbox('Program type', ['All'] + sorted({p['program_type'] for p in projects}))
        selected_paid = paid_filter.selectbox('Paid / Volunteer', ['All', 'Paid', 'Volunteer'])
        filtered = []
        for p in projects:
            if selected_department != 'All' and p['department'] != selected_department: continue
            if selected_program != 'All' and p['program_type'] != selected_program: continue
            if selected_paid == 'Paid' and not p['paid']: continue
            if selected_paid == 'Volunteer' and p['paid']: continue
            filtered.append(p)
        ranked = sorted(filtered, key=lambda p: project_match_percentage(p, profile), reverse=True)
        for p in ranked:
            match = project_match_percentage(p, profile)
            st.markdown(f"<div class='project-card'><div class='section-title'>{p['title']}</div><div class='muted'>{p['program_type']} · {p['department']} · Supervisor: {p['faculty_name']}</div><div style='margin-top:8px'>{p['abstract']}</div><div style='margin-top:8px'>{tag_html(p['skills'])}</div><div style='margin-top:8px'><b>Compatibility:</b> {match}%</div></div>", unsafe_allow_html=True)
            if st.button(f"Apply to {p['id']}", key=f"apply_{p['id']}", use_container_width=True):
                if not profile.get('cv'):
                    st.warning('Please upload your CV in the Research Profile tab before applying.')
                else:
                    ok, message = add_application(p['id'], username)
                    st.success(message) if ok else st.warning(message)

    with tabs[3]:
        df = applications_df('student', username)
        if not df.empty: st.dataframe(df, use_container_width=True, hide_index=True)
        else: st.info('You have not applied to any opportunities yet.')

    with tabs[4]:
        my_apps = list_applications('student', username)
        if not my_apps:
            st.info('Apply to a project to view its milestones and deliverables here.')
        else:
            selected_app = st.selectbox('Select accepted or active application', [f"{a['application_id']} · {a['project_title']}" for a in my_apps])
            chosen = next(a for a in my_apps if f"{a['application_id']} · {a['project_title']}" == selected_app)
            project = next((p for p in list_projects() if p['id'] == chosen['project_id']), None)
            if project:
                st.markdown(f"<div class='section-card'><div class='section-title'>{project['title']}</div><div class='muted'>{project['timeline']} · Status: {chosen['status']}</div></div>", unsafe_allow_html=True)
                if project['milestones']:
                    st.dataframe(pd.DataFrame([{'name': m['name'], 'due': m['due'], 'status': m['status']} for m in project['milestones']]), use_container_width=True, hide_index=True)
                if project['deliverables']:
                    st.markdown("<div class='section-title'>Deliverables</div>", unsafe_allow_html=True)
                    for item in project['deliverables']:
                        st.markdown(f"- {item}")

    with tabs[5]:
        st.markdown("<div class='section-title'>Research Idea Submission Portal</div>", unsafe_allow_html=True)
        with st.form('idea_form'):
            idea_title = st.text_input('Idea title')
            idea_desc = st.text_area('Idea summary', height=120)
            if st.form_submit_button('Submit Idea', use_container_width=True) and idea_title.strip() and idea_desc.strip():
                add_research_idea(username, idea_title, idea_desc)
                st.success('Research idea submitted for faculty review.')
                st.rerun()
        if profile['idea_submissions']:
            for idea in profile['idea_submissions']:
                st.markdown(f"<div class='section-card'><div class='section-title'>{idea['title']}</div><div>{idea['summary']}</div><div style='margin-top:10px'><b>Status:</b> {idea['status']}</div>{f"<div style='margin-top:6px'><b>Faculty note:</b> {idea['faculty_notes']}</div>" if idea['faculty_notes'] else ''}</div>", unsafe_allow_html=True)

    with tabs[6]:
        render_messenger(username)
