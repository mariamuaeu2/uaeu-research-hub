import streamlit as st


def load_css():
    st.markdown(
        """
        <style>
        :root {
            --uaeu-maroon: #7A1F2B;
            --uaeu-maroon-dark: #5f1821;
            --uaeu-sand: #F6F0EA;
            --uaeu-gold: #C8A96B;
            --uaeu-text: #2b2b2b;
            --uaeu-muted: #6c757d;
            --uaeu-border: #e6d8c8;
            --bubble-self: #7A1F2B;
            --bubble-other: #f1f2f6;
        }

        html, body, [class*="css"]  {
            font-size: 14px;
        }

        .stApp {
            background: linear-gradient(180deg, #fffdfa 0%, #f7f1eb 100%);
            color: var(--uaeu-text);
        }

        .block-container {
            padding-top: 2.2rem;
            padding-bottom: 2rem;
            max-width: 1450px;
        }

        .top-brand {
            background: linear-gradient(135deg, var(--uaeu-maroon) 0%, #9b3445 100%);
            color: white;
            padding: 18px 20px;
            border-radius: 16px;
            font-size: 1.35rem;
            font-weight: 700;
            line-height: 1.25;
            box-shadow: 0 10px 24px rgba(122,31,43,0.18);
            margin: 0.35rem 0 0.8rem 0;
        }

        .top-user {
            background: white;
            border: 1px solid var(--uaeu-border);
            padding: 14px 16px;
            border-radius: 16px;
            font-size: 0.95rem;
            line-height: 1.45;
            margin: 0.35rem 0 0.8rem 0;
        }

        .hero-card, .section-card, .metric-card, .profile-card, .project-card, .status-card {
            background: white;
            border: 1px solid var(--uaeu-border);
            border-radius: 18px;
            padding: 16px 18px;
            margin-bottom: 12px;
            box-shadow: 0 6px 20px rgba(44, 38, 32, 0.05);
            overflow-wrap: anywhere;
            word-break: break-word;
        }

        .hero-card {
            background: linear-gradient(135deg, rgba(122,31,43,0.98) 0%, rgba(122,31,43,0.9) 65%, rgba(200,169,107,0.85) 100%);
            color: white;
        }

        .section-title {
            font-size: 1.05rem;
            line-height: 1.35;
            font-weight: 700;
            color: var(--uaeu-maroon);
            margin-bottom: 0.45rem;
        }

        .section-subtitle {
            font-size: 0.88rem;
            color: var(--uaeu-muted);
            margin-bottom: 0.6rem;
            line-height: 1.4;
        }

        .mini-label {
            font-size: 0.75rem;
            color: var(--uaeu-muted);
            text-transform: uppercase;
            letter-spacing: 0.05em;
            margin-bottom: 0.2rem;
        }

        .big-number {
            font-size: 1.55rem;
            font-weight: 700;
            color: var(--uaeu-maroon);
            line-height: 1.2;
        }

        .badge {
            display: inline-block;
            background: #f8e7d2;
            color: var(--uaeu-maroon-dark);
            border: 1px solid #efd8b3;
            border-radius: 999px;
            padding: 4px 10px;
            margin: 3px 5px 3px 0;
            font-size: 0.78rem;
            white-space: normal;
        }

        .muted {
            color: var(--uaeu-muted);
            font-size: 0.88rem;
            line-height: 1.45;
        }

        .contact-item {
            background: white;
            border: 1px solid var(--uaeu-border);
            border-radius: 14px;
            padding: 10px 12px;
            margin-bottom: 8px;
        }

        .message-shell {
            background: white;
            border: 1px solid var(--uaeu-border);
            border-radius: 18px;
            padding: 12px 14px;
            min-height: 420px;
            max-height: 560px;
            overflow-y: auto;
        }

        .message-row {
            display: flex;
            margin: 10px 0;
            width: 100%;
        }

        .message-row.self {
            justify-content: flex-end;
        }

        .message-row.other {
            justify-content: flex-start;
        }

        .bubble {
            max-width: 78%;
            padding: 10px 12px;
            border-radius: 16px;
            font-size: 0.9rem;
            line-height: 1.4;
            overflow-wrap: anywhere;
            word-break: break-word;
            box-shadow: 0 4px 12px rgba(0,0,0,0.06);
        }

        .bubble.self {
            background: var(--bubble-self);
            color: white;
            border-bottom-right-radius: 4px;
        }

        .bubble.other {
            background: var(--bubble-other);
            color: #1f2937;
            border-bottom-left-radius: 4px;
        }

        .bubble-meta {
            font-size: 0.72rem;
            margin-top: 5px;
            opacity: 0.8;
        }

        .attachment-chip {
            margin-top: 8px;
            display: inline-block;
            padding: 5px 9px;
            border-radius: 999px;
            background: rgba(255,255,255,0.18);
            border: 1px solid rgba(255,255,255,0.28);
            font-size: 0.78rem;
        }

        .bubble.other .attachment-chip {
            background: #ffffff;
            border-color: #dfe4ea;
        }

        .chat-head {
            background: linear-gradient(135deg, #fff 0%, #f7efe6 100%);
            border: 1px solid var(--uaeu-border);
            border-radius: 16px;
            padding: 12px 14px;
            margin-bottom: 10px;
        }

        div[data-testid='stFileUploader'] section {
            padding: 0.4rem !important;
        }

        .small-text, .stMarkdown p, label, .stSelectbox div, .stTextInput div, .stTextArea textarea {
            font-size: 0.92rem !important;
        }

        .stTabs [data-baseweb='tab-list'] {
            gap: 6px;
            flex-wrap: wrap;
        }

        .stTabs [data-baseweb='tab'] {
            background: white;
            border-radius: 10px 10px 0 0;
            padding: 10px 14px;
            border: 1px solid var(--uaeu-border);
        }

        .stTabs [aria-selected='true'] {
            background: #f8efe5 !important;
            color: var(--uaeu-maroon) !important;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
