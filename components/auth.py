import streamlit as st
from db.api import get_user_by_username


def render_login():
    st.markdown(
        """
        <div class='hero-card'>
            <div style='font-size:1.75rem;font-weight:700;'>UAEU Research Hub</div>
            <div style='margin-top:6px;font-size:0.98rem;'>Database-backed Streamlit demo for administration, faculty, and student interfaces.</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    c1, c2, c3 = st.columns([1.3, 1.1, 1.3])
    with c2:
        st.markdown("<div class='section-card'><div class='section-title'>Demo Login</div><div class='section-subtitle'>Use one of the three usernames below.</div></div>", unsafe_allow_html=True)
        username = st.text_input('Username', placeholder='admin1 / faculty1 / student1')
        if st.button('Enter Demo', use_container_width=True):
            username = username.strip().lower()
            user = get_user_by_username(username)
            if user:
                st.session_state.logged_in = True
                st.session_state.current_user = user
                st.rerun()
            else:
                st.error('Invalid username. Use admin1, faculty1, or student1.')

        st.info('Demo users: admin1, faculty1, student1')
