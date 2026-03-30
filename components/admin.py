import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from utils.helpers import info_card
from db.api import list_projects, list_applications, create_project, update_project, list_announcements, add_announcement, get_impact_metrics


def render_admin_dashboard():
    st.markdown(
        """
        <div class='hero-card'>
            <div style='font-size:1.45rem;font-weight:700;'>Administration Dashboard</div>
            <div style='margin-top:6px;'>Monitor UAEU research opportunities, project flow, applications, milestones, and announcements from one place.</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    projects = list_projects()
    applications = list_applications()
    announcements = list_announcements()
    impact = get_impact_metrics()

    tabs = st.tabs(['Overview', 'Project Management', 'Progress Tracking', 'Impact Analytics', 'Announcements'])

    with tabs[0]:
        c1, c2, c3, c4 = st.columns(4)
        with c1:
            info_card('Active Projects', len(projects), 'Across SGP, SURE+, SDG, District 4.0, and RA opportunities')
        with c2:
            info_card('Applications', len(applications), 'Student submissions currently tracked in the platform')
        with c3:
            info_card('Open Opportunities', len([p for p in projects if p['status'] == 'Open']), 'Projects visible to students right now')
        with c4:
            info_card('Milestones Tracked', sum(len(p.get('milestones', [])) for p in projects), 'Milestones currently monitored across projects')

        df = pd.DataFrame([
            {'ID': p['id'], 'Title': p['title'], 'Program': p['program_type'], 'Department': p['department'], 'Faculty': p['faculty_name'], 'Status': p['status'], 'Capacity': p['capacity']}
            for p in projects
        ])
        st.markdown("<div class='section-title'>Opportunity Snapshot</div>", unsafe_allow_html=True)
        st.dataframe(df, use_container_width=True, hide_index=True)

    with tabs[1]:
        left, right = st.columns([1.1, 1.3], gap='medium')
        with left:
            st.markdown("<div class='section-title'>Create New Opportunity</div>", unsafe_allow_html=True)
            with st.form('create_project'):
                title = st.text_input('Project title')
                program_type = st.selectbox('Program type', ['SGP', 'SURE+', 'District 4.0', 'SDG', 'RA'])
                department = st.text_input('Department')
                research_centre = st.text_input('Research centre')
                funding_type = st.selectbox('Funding type', ['Volunteer', 'Paid'])
                abstract = st.text_area('Abstract', height=110)
                skills = st.text_input('Required skills (comma separated)')
                qualifications = st.text_area('Qualifications', height=90)
                timeline = st.text_input('Timeline', placeholder='Apr 2026 - Sep 2026')
                duration = st.text_input('Duration')
                capacity = st.number_input('Maximum students', min_value=1, max_value=20, value=3)
                submit = st.form_submit_button('Create Opportunity', use_container_width=True)
                if submit and title.strip():
                    project_id = create_project({
                        'title': title, 'program_type': program_type, 'department': department, 'research_centre': research_centre,
                        'funding_type': funding_type, 'faculty_owner': 'faculty1', 'faculty_name': 'Dr. Sara Al Mansoori',
                        'abstract': abstract, 'skills': [s.strip() for s in skills.split(',') if s.strip()], 'qualifications': qualifications,
                        'duration': duration, 'timeline': timeline, 'capacity': int(capacity), 'status': 'Open', 'deliverables': []
                    })
                    st.success(f'{project_id} created successfully.')
                    st.rerun()
        with right:
            st.markdown("<div class='section-title'>Edit or Archive Opportunity</div>", unsafe_allow_html=True)
            choices = {f"{p['id']} · {p['title']}": p for p in projects}
            selected_label = st.selectbox('Select opportunity', list(choices.keys()))
            project = choices[selected_label]
            with st.form('edit_project'):
                e_title = st.text_input('Project title', value=project['title'])
                e_status = st.selectbox('Status', ['Open', 'Closed', 'Archived'], index=['Open', 'Closed', 'Archived'].index(project['status']))
                e_capacity = st.number_input('Capacity', min_value=1, max_value=20, value=project['capacity'])
                e_timeline = st.text_input('Timeline', value=project['timeline'])
                e_abstract = st.text_area('Abstract', value=project['abstract'], height=120)
                submitted = st.form_submit_button('Save Changes', use_container_width=True)
                if submitted:
                    update_project(project['id'], title=e_title, status=e_status, capacity=int(e_capacity), timeline=e_timeline, abstract=e_abstract)
                    st.success('Opportunity updated.')
                    st.rerun()

    with tabs[2]:
        st.markdown("<div class='section-title'>Group and Progress Tracking</div>", unsafe_allow_html=True)
        for project in projects:
            st.markdown(f"<div class='project-card'><div class='section-title'>{project['id']} · {project['title']}</div><div class='muted'>{project['program_type']} · {project['department']} · {project['timeline']}</div></div>", unsafe_allow_html=True)
            if project['milestones']:
                st.dataframe(pd.DataFrame([{'name': m['name'], 'due': m['due'], 'status': m['status']} for m in project['milestones']]), use_container_width=True, hide_index=True)
            else:
                st.info('No milestones added yet for this opportunity.')

    with tabs[3]:
        c1, c2 = st.columns([1.3, 1])
        with c1:
            counts = {'Publications': impact['publications'], 'Awards': impact['awards'], 'Completed Projects': impact['completed_projects']}
            fig, ax = plt.subplots(figsize=(7, 4))
            ax.bar(list(counts.keys()), list(counts.values()))
            ax.set_title('Research Output Overview')
            ax.set_ylabel('Count')
            st.pyplot(fig, clear_figure=True)
        with c2:
            info_card('Participation Rate', f"{impact['participation_rate']}%", 'Student participation across tracked research activities')
            info_card('Publications', impact['publications'], 'Demo value for research output monitoring')
            info_card('Awards', impact['awards'], 'Demo value for recognition tracking')

    with tabs[4]:
        st.markdown("<div class='section-title'>Announcements and Important Research Dates</div>", unsafe_allow_html=True)
        with st.form('announcement_form'):
            title = st.text_input('Announcement title')
            body = st.text_area('Announcement body', height=100)
            submit = st.form_submit_button('Post Announcement', use_container_width=True)
            if submit and title.strip() and body.strip():
                add_announcement(title, body)
                st.success('Announcement posted.')
                st.rerun()
        for ann in announcements:
            st.markdown(f"<div class='section-card'><div class='section-title'>{ann['title']}</div><div class='muted'>{ann['date']}</div><div style='margin-top:8px'>{ann['body']}</div></div>", unsafe_allow_html=True)
