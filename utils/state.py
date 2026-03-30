import streamlit as st
from db.api import ensure_db, reset_db


def init_state():
    ensure_db()
    if 'logged_in' not in st.session_state:
        st.session_state.logged_in = False
    if 'current_user' not in st.session_state:
        st.session_state.current_user = None
    if 'active_chat' not in st.session_state:
        st.session_state.active_chat = None


def reset_demo_data():
    reset_db()
    st.session_state.active_chat = None
