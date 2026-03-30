import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from utils.helpers import info_card, applications_df, update_application_status, tag_html, project_match_percentage, find_user_name
from components.messaging import render_messenger
from db.api import get_faculty_profile, get_student_profile, list_projects, update_faculty_profile, update_project, add_milestone, update_milestone, delete_milestone, list_applications, list_research_ideas, update_research_idea


def render_faculty_dashboard():
    username = 'faculty1'
    profile = get_faculty_profile(username)
    student_profile = get_student_profile('student1')
    st.session_state.student_profile = student_profile
    my_projects = list_projects(faculty_owner=username)
    my_apps = list_applications('faculty', username)

    st.markdown("""
        <div class='hero-card'>
            <div style='font-size:1.45rem;font-weight:700;'>Faculty Interface</div>
            <div style='margin-top:6px;'>Manage research postings, review applicants, track supervision capacity, and collaborate with students.</div>
        </div>
        """, unsafe_allow_html=True)

    tabs = st.tabs(['Overview', 'Research Profile', 'My Projects', 'Applications', 'Research Ideas', 'Analytics', 'Messaging'])

    with tabs[0]:
        c1, c2, c3, c4 = st.columns(4)
        with c1:
            info_card('My Projects', len(my_projects), 'Posted by this faculty account')
        with c2:
            info_card('Applications Received', len(my_apps), 'Across all open opportunities')
        with c3:
            info_card('Open Postings', len([p for p in my_projects if p['status'] == 'Open']), 'Currently visible to students')
        with c4:
            info_card('Supervision Status', profile['supervision_capacity'], 'Current availability indicator')
        st.markdown("<div class='section-title'>Smart Matching Snapshot</div>", unsafe_allow_html=True)
        for p in my_projects:
            match = project_match_percentage(p, student_profile)
            st.markdown(f"<div class='project-card'><div class='section-title'>{p['title']}</div><div class='muted'>{p['program_type']} · {p['timeline']} · Capacity {p['capacity']}</div><div style='margin-top:8px'>{p['abstract']}</div><div style='margin-top:8px'>{tag_html(p['skills'])}</div><div style='margin-top:10px'><b>Mock compatibility with {find_user_name('student1')}:</b> {match}%</div></div>", unsafe_allow_html=True)

    with tabs[1]:
        with st.form('faculty_profile'):
            interests = st.text_input('Research interests', value=', '.join(profile['research_interests']))
            expertise = st.text_input('Areas of expertise', value=', '.join(profile['expertise']))
            ongoing = st.text_area('Ongoing projects', value='\n'.join(profile['ongoing_projects']), height=90)
            past = st.text_area('Past projects', value='\n'.join(profile['past_projects']), height=90)
            publications = st.text_area('Publications', value='\n'.join(profile['publications']), height=100)
            capacity = st.selectbox('Supervision availability', ['Available for new SGP students', 'Full capacity', 'Open for funded research only'], index=['Available for new SGP students', 'Full capacity', 'Open for funded research only'].index(profile['supervision_capacity']))
            save = st.form_submit_button('Save Profile', use_container_width=True)
            if save:
                update_faculty_profile(username, [x.strip() for x in interests.split(',') if x.strip()], [x.strip() for x in expertise.split(',') if x.strip()], [x.strip() for x in ongoing.splitlines() if x.strip()], [x.strip() for x in past.splitlines() if x.strip()], [x.strip() for x in publications.splitlines() if x.strip()], capacity)
                st.success('Faculty profile updated.')
                st.rerun()

    with tabs[2]:
        options = {f"{p['id']} · {p['title']}": p for p in my_projects}
        selected = st.selectbox('Select project', list(options.keys()))
        project = options[selected]
        with st.form('faculty_project_edit'):
            title = st.text_input('Title', value=project['title'])
            status = st.selectbox('Status', ['Open', 'Closed', 'Archived'], index=['Open', 'Closed', 'Archived'].index(project['status']))
            capacity = st.number_input('Capacity', min_value=1, max_value=20, value=project['capacity'])
            qualifications = st.text_area('Qualifications', value=project['qualifications'], height=100)
            save = st.form_submit_button('Update Project', use_container_width=True)
            if save:
                update_project(project['id'], title=title, status=status, capacity=int(capacity), qualifications=qualifications)
                st.success('Project updated.')
                st.rerun()
        st.markdown("<div class='section-title'>Milestones</div>", unsafe_allow_html=True)
        if project['milestones']:
            st.dataframe(pd.DataFrame([{'name': m['name'], 'due': m['due'], 'status': m['status']} for m in project['milestones']]), use_container_width=True, hide_index=True)
        else:
            st.info('No milestones added yet.')
        with st.form(f"add_milestone_{project['id']}"):
            new_name = st.text_input('Milestone name')
            new_due = st.date_input('Due date')
            new_status = st.selectbox('Milestone status', ['Upcoming', 'In Progress', 'Completed'])
            if st.form_submit_button('Add Milestone', use_container_width=True) and new_name.strip():
                add_milestone(project['id'], new_name.strip(), str(new_due), new_status)
                st.success('Milestone added.')
                st.rerun()
        if project['milestones']:
            labels = [f"{i+1}. {m['name']}" for i, m in enumerate(project['milestones'])]
            selected_label = st.selectbox('Edit milestone', labels)
            idx = labels.index(selected_label)
            milestone = project['milestones'][idx]
            with st.form(f"edit_milestone_{milestone['id']}"):
                edit_name = st.text_input('Milestone title', value=milestone['name'])
                edit_due = st.text_input('Due date', value=milestone['due'])
                edit_status = st.selectbox('Status', ['Upcoming', 'In Progress', 'Completed'], index=['Upcoming', 'In Progress', 'Completed'].index(milestone['status']))
                c1, c2 = st.columns(2)
                save_m = c1.form_submit_button('Save Milestone', use_container_width=True)
                del_m = c2.form_submit_button('Delete Milestone', use_container_width=True)
                if save_m:
                    update_milestone(milestone['id'], edit_name.strip() or milestone['name'], edit_due.strip() or milestone['due'], edit_status)
                    st.success('Milestone updated.')
                    st.rerun()
                if del_m:
                    delete_milestone(milestone['id'])
                    st.success('Milestone removed.')
                    st.rerun()

    with tabs[3]:
        df = applications_df('faculty', username)
        if not df.empty:
            st.dataframe(df, use_container_width=True, hide_index=True)
        else:
            st.info('No applications received yet.')
        for app in my_apps:
            project = next((p for p in my_projects if p['id'] == app['project_id']), None)
            match = app.get('compatibility_percentage') or (project_match_percentage(project, student_profile) if project else '-')
            st.markdown(f"<div class='section-card'><div class='section-title'>{app['application_id']} · {app['student_name']}</div><div class='muted'>{app['project_title']} · {app['submitted_at']}</div><div style='margin-top:8px'><b>Status:</b> {app['status']}</div><div style='margin-top:6px'><b>Mock compatibility:</b> {match}%</div></div>", unsafe_allow_html=True)
            c1, c2, c3 = st.columns(3)
            if c1.button('Accept', key=f"accept_{app['application_id']}", use_container_width=True):
                update_application_status(app['application_id'], 'Accepted'); st.rerun()
            if c2.button('Shortlist', key=f"shortlist_{app['application_id']}", use_container_width=True):
                update_application_status(app['application_id'], 'Shortlisted'); st.rerun()
            if c3.button('Reject', key=f"reject_{app['application_id']}", use_container_width=True):
                update_application_status(app['application_id'], 'Rejected'); st.rerun()
            for doc_key in ['cv', 'transcript', 'proposal']:
                doc = app.get('documents', {}).get(doc_key)
                if doc:
                    st.download_button(f"Download {doc_key.title()} - {doc['name']}", data=doc['bytes'], file_name=doc['name'], mime=doc['type'], key=f"{app['application_id']}_{doc_key}")

    with tabs[4]:
        ideas = list_research_ideas()
        st.markdown("<div class='section-title'>Student Research Ideas</div>", unsafe_allow_html=True)
        if not ideas:
            st.info('No student ideas submitted yet.')
        else:
            for idea in ideas:
                st.markdown(f"<div class='section-card'><div class='section-title'>{idea['title']}</div><div class='muted'>Submitted by {find_user_name(idea['student_username'])}</div><div style='margin-top:8px'>{idea['summary']}</div><div style='margin-top:10px'><b>Status:</b> {idea['status']}</div>{f"<div style='margin-top:6px'><b>Faculty note:</b> {idea['faculty_notes']}</div>" if idea['faculty_notes'] else ''}</div>", unsafe_allow_html=True)
                current_note = st.text_input('Faculty note', value=idea['faculty_notes'] or '', key=f"faculty_idea_note_{idea['id']}")
                c1, c2 = st.columns(2)
                if c1.button('Accept Idea', key=f"accept_idea_{idea['id']}", use_container_width=True):
                    update_research_idea(idea['id'], 'Accepted by Faculty', current_note.strip())
                    st.success('Research idea accepted.')
                    st.rerun()
                if c2.button('Mark Under Review', key=f"review_idea_{idea['id']}", use_container_width=True):
                    update_research_idea(idea['id'], 'Under Review', current_note.strip())
                    st.success('Idea status updated.')
                    st.rerun()

    with tabs[5]:
        c1, c2 = st.columns([1.2, 1])
        with c1:
            counts = {}
            for p in my_projects:
                counts[p['program_type']] = counts.get(p['program_type'], 0) + 1
            if counts:
                fig, ax = plt.subplots(figsize=(7, 4))
                ax.bar(list(counts.keys()), list(counts.values()))
                ax.set_title('Projects by Program Type')
                ax.set_ylabel('Count')
                st.pyplot(fig, clear_figure=True)
        with c2:
            status_counts = {'Accepted': 0, 'Shortlisted': 0, 'Under Review': 0, 'Rejected': 0}
            for a in my_apps:
                status_counts[a['status']] = status_counts.get(a['status'], 0) + 1
            for k, v in status_counts.items():
                info_card(k, v, 'Application pipeline')

    with tabs[6]:
        render_messenger(username)
