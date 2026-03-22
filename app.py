import streamlit as st
from bridge import LegalBrain
from style_utils import apply_custom_styles

# -----------------------------
# CONFIG
# -----------------------------
st.set_page_config(
    page_title="Nyaya AI",
    page_icon="⚖️",
    layout="wide"
)

apply_custom_styles()
brain = LegalBrain()

# =============================
# SESSION STATE
# =============================
if "mode" not in st.session_state:
    st.session_state.mode = "chat"

if "messages" not in st.session_state:
    st.session_state.messages = []

if "doc_file" not in st.session_state:
    st.session_state.doc_file = None

# =============================
# SIDEBAR
# =============================
with st.sidebar:
    st.markdown(
        """
        <div style="text-align:center;padding:28px 0;">
            <img src="https://cdn-icons-png.flaticon.com/512/1048/1048953.png" width="70">
            <h2 style="margin:10px 0 0 0;">Nyaya AI</h2>
            <p style="color:#94a3b8;">Indian Legal Assistant</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    persona = st.selectbox(
        "User Perspective",
        ["Citizen", "Law Student", "Legal Advocate"]
    )

# =============================
# HEADER
# =============================
st.markdown(
    """
    <div style="
        background:linear-gradient(90deg,#0f172a,#1e293b);
        padding:24px 32px;
        border-radius:16px;
        margin-bottom:18px;
    ">
        <h2 style="margin:0;">⚖️ Nyaya AI</h2>
        <p style="margin:0;color:#94a3b8;">
        AI Legal Assistant for Indian Law
        </p>
    </div>
    """,
    unsafe_allow_html=True
)

# =============================
# MODE SWITCH (ICON BUTTONS)
# =============================
c1, c2 = st.columns(2)

with c1:
    if st.button(
        "💬 Legal Consultation",
        use_container_width=True,
        type="primary" if st.session_state.mode == "chat" else "secondary"
    ):
        st.session_state.mode = "chat"
        st.rerun()

with c2:
    if st.button(
        "📑 Document Intelligence",
        use_container_width=True,
        type="primary" if st.session_state.mode == "doc" else "secondary"
    ):
        st.session_state.mode = "doc"
        st.rerun()

st.markdown("<div style='height:18px'></div>", unsafe_allow_html=True)

# =============================
# CHAT MODE
# =============================
if st.session_state.mode == "chat":

    st.markdown("### 💬 Legal Consultation")

    chat_area = st.container(height=520)

    with chat_area:
        for msg in st.session_state.messages:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])

    prompt = st.chat_input(
        "Ask about FIR, rights, IPC sections, procedures…"
    )

    if prompt:
        st.session_state.messages.append(
            {"role": "user", "content": prompt}
        )

        with chat_area:
            with st.chat_message("user"):
                st.markdown(prompt)

            with st.chat_message("assistant"):
                answer = st.write_stream(
                    brain.ask(prompt, persona)
                )

        st.session_state.messages.append(
            {"role": "assistant", "content": answer}
        )

        # AI DISCLAIMER
        st.info(
            "⚠️ This is an AI-generated legal explanation for informational purposes only. "
            "It does not constitute professional legal advice."
        )

# =============================
# DOCUMENT MODE
# =============================
if st.session_state.mode == "doc":

    st.markdown("### 📑 Document Intelligence")

    uploaded = st.file_uploader(
        "Upload legal document (PDF)",
        type=["pdf"]
    )

    if uploaded:
        st.session_state.doc_file = uploaded

    if st.session_state.doc_file:
        doc = st.session_state.doc_file

        st.markdown(
            f"""
            <div class="doc-card">
                <h4>📄 {doc.name}</h4>
                <p>Ready for analysis</p>
            </div>
            """,
            unsafe_allow_html=True
        )

        if st.button("✨ Generate Summary"):
            with st.spinner("Analyzing document…"):
                summary = brain.summarize_document(doc, persona)

            st.markdown("#### 🧾 Document Summary")
            st.markdown(summary)

            # AI DISCLAIMER
            st.info(
                "⚠️ This summary is AI-generated and provided for informational purposes only. "
                "Please verify with a qualified legal professional."
            )

    else:
        st.markdown(
            """
            <div class="doc-empty">
                <h4>No document uploaded</h4>
                <p>Upload FIR, Notice, Agreement or Complaint PDF</p>
            </div>
            """,
            unsafe_allow_html=True
        )