import html
import streamlit as st
from db.api import list_chats_for_user, add_chat_message
from utils.helpers import find_user_name


def render_messenger(current_username):
    chats = list_chats_for_user(current_username)
    if not chats:
        st.info('No chats available yet.')
        return
    if st.session_state.active_chat not in chats:
        st.session_state.active_chat = list(chats.keys())[0]
    left, right = st.columns([1.05, 2.4], gap='medium')
    with left:
        st.markdown("<div class='section-card'><div class='section-title'>Messages</div><div class='section-subtitle'>Direct messages and group chats</div></div>", unsafe_allow_html=True)
        for chat_id, chat in chats.items():
            label = f"{'👥' if chat['type'] == 'group' else '💬'} {chat['name']}"
            if st.button(label, key=f'chat_{chat_id}', use_container_width=True):
                st.session_state.active_chat = chat_id
                st.rerun()
            st.markdown("<div class='contact-item'><span class='muted'>" + html.escape(', '.join([find_user_name(u) for u in chat['participants']])) + "</span></div>", unsafe_allow_html=True)
    chat = chats[st.session_state.active_chat]
    with right:
        st.markdown(f"<div class='chat-head'><div class='section-title' style='margin-bottom:0.2rem'>{html.escape(chat['name'])}</div><div class='muted'>{'Group chat' if chat['type']=='group' else 'Direct message'} · {html.escape(', '.join([find_user_name(u) for u in chat['participants']]))}</div></div>", unsafe_allow_html=True)
        html_parts = ["<div class='message-shell'>"]
        for msg in chat['messages']:
            side = 'self' if msg['sender'] == current_username else 'other'
            sender_name = 'You' if side == 'self' else find_user_name(msg['sender'])
            text = html.escape(msg.get('text') or '').replace('\n', '<br>')
            attachment_line = f"<div class='attachment-chip'>📎 {html.escape(msg['attachment']['name'])}</div>" if msg.get('attachment') else ''
            body = text if text else '<i>Attachment shared</i>'
            html_parts.append(f"<div class='message-row {side}'><div class='bubble {side}'><div>{body}</div>{attachment_line}<div class='bubble-meta'>{html.escape(sender_name)} · {html.escape(msg['timestamp'])}</div></div></div>")
        html_parts.append("</div>")
        st.markdown(''.join(html_parts), unsafe_allow_html=True)
        attachments = [(idx, msg['attachment']) for idx, msg in enumerate(chat['messages']) if msg.get('attachment')]
        if attachments:
            st.markdown("<div class='section-title' style='margin-top:0.8rem'>Shared Files</div>", unsafe_allow_html=True)
            dl_cols = st.columns(min(3, max(1, len(attachments))))
            for i, (_, att) in enumerate(attachments):
                with dl_cols[i % len(dl_cols)]:
                    st.download_button(f"Download {att['name']}", data=att['bytes'], file_name=att['name'], mime=att['type'], key=f"download_{chat['name']}_{i}_{att['name']}")
        with st.form(f'compose_{st.session_state.active_chat}', clear_on_submit=True):
            message_text = st.text_area('Message', height=90, placeholder='Type a message...')
            upload = st.file_uploader('Attach file', key=f'upload_{st.session_state.active_chat}')
            submitted = st.form_submit_button('Send', use_container_width=True)
            if submitted:
                attachment = None
                if upload is not None:
                    attachment = {'name': upload.name, 'bytes': upload.getvalue(), 'type': upload.type or 'application/octet-stream'}
                if message_text.strip() or attachment:
                    add_chat_message(st.session_state.active_chat, current_username, message_text.strip(), attachment)
                    st.rerun()
                else:
                    st.warning('Write a message or attach a file before sending.')
