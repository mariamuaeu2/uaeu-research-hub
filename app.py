import streamlit as st
from utils.state import init_state, reset_demo_data
from utils.styles import load_css
from components.auth import render_login
from components.admin import render_admin_dashboard
from components.faculty import render_faculty_dashboard
from components.student import render_student_dashboard

st.set_page_config(
    page_title='UAEU Research Hub Demo',
    page_icon='🎓',
    layout='wide',
    initial_sidebar_state='collapsed'
)

load_css()
init_state()

if not st.session_state.get('logged_in'):
    render_login()
else:
    user = st.session_state.current_user
    st.markdown("<div style='height:0.2rem'></div>", unsafe_allow_html=True)
    col1, col2, col3 = st.columns([5, 3, 2])
    with col1:
        st.markdown(f"<div class='top-brand'>UAEU Research Hub Demo</div>", unsafe_allow_html=True)
    with col2:
        st.markdown(f"<div class='top-user'>Signed in as <b>{user['name']}</b> ({user['role'].title()})</div>", unsafe_allow_html=True)
    with col3:
        c1, c2 = st.columns(2)
        with c1:
            if st.button('Reset Demo', use_container_width=True):
                reset_demo_data()
                st.rerun()
        with c2:
            if st.button('Logout', use_container_width=True):
                st.session_state.logged_in = False
                st.session_state.current_user = None
                st.session_state.active_chat = None
                st.rerun()

    role = user['role']
    if role == 'admin':
        render_admin_dashboard()
    elif role == 'faculty':
        render_faculty_dashboard()
    elif role == 'student':
        render_student_dashboard()
