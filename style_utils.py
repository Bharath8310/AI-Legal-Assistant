def apply_custom_styles():
    import streamlit as st
    st.markdown(
        """
        <style>

        /* background */
        .stApp {
            background-color:#0b1120;
            color:#e5e7eb;
        }

        /* metric cards */
        .metric-card {
            background:linear-gradient(135deg,#1e293b,#0f172a);
            padding:18px;
            border-radius:12px;
            border:1px solid #1f2937;
        }

        .metric-card h4 {
            margin:0;
            color:#94a3b8;
        }

        .metric-card h2 {
            margin:6px 0 0 0;
        }

        /* document card */
        .doc-card {
            background:linear-gradient(135deg,#1f2937,#020617);
            padding:16px;
            border-radius:12px;
            border:1px solid #334155;
        }

        /* empty doc */
        .doc-empty {
            background:#020617;
            border:1px dashed #334155;
            padding:18px;
            border-radius:12px;
            text-align:center;
            color:#94a3b8;
        }

        /* chat bubbles */
        .stChatMessage {
            border-radius:12px;
        }

        </style>
        """,
        unsafe_allow_html=True
    )