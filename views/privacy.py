import streamlit as st

from palmsense.ui import card, hero, page_link_to, section


def _items(items: list[str]) -> str:
    return "<ul class='ps-list'>" + "".join(f"<li>{i}</li>" for i in items) + "</ul>"


def render():
    hero(
        "Responsible use",
        "Privacy and data policy",
        "How PalmSense protects your biometric templates, email address and activity data.",
    )

    k1, k2, k3 = st.columns(3)
    with k1:
        card("01", "No raw images", "Photos are processed in memory and discarded. Only numerical features are kept.")
    with k2:
        card("02", "Encrypted templates", "Biometric vectors are encrypted with Fernet (AES) using a key from your .env file.")
    with k3:
        card("03", "Right to delete", "You can erase your account, template and history at any time.")

    a, b = st.columns(2, gap="large")
    with a:
        with st.container(key="ps-box-policy"):
            section("Data policy")
            st.markdown(_items([
                "<b>Consent first</b> — nobody is enrolled without ticking the consent box.",
                "<b>Email usage</b> — your email is stored solely to send you your requested palm reading reports.",
                "<b>No raw images</b> — photos are processed in memory and discarded; only encrypted feature vectors are kept.",
                "<b>Encrypted templates</b> — biometric vectors are encrypted with Fernet (AES) using a key from <code>.env</code>.",
                "<b>Activity and audit logs</b> — logins, logouts and report actions are logged for system monitoring by the admin.",
                "<b>Right to delete</b> — an admin can permanently delete your account and encrypted templates on request.",
                "<b>Secrets</b> — API keys, admin credentials, SMTP settings and the encryption key live only in <code>.env</code> (git-ignored).",
            ]), unsafe_allow_html=True)
    with b:
        with st.container(key="ps-box-limits"):
            section("Known limitations")
            st.markdown("""
- **Spoofing:** a printed or on-screen palm photo may be accepted - there is **no liveness detection**.
- **Small dataset:** ~10 participants only supports proof-of-concept conclusions.
- **Lighting and pose:** strong shadows, closed fingers or unusual backgrounds can cause rejections.
- **Not for real security:** do not use this prototype for high-stakes access control.
- **Palmistry** is entertainment only - readings are not scientific predictions.
""")

    if st.session_state.get("auth_role") == "admin":
        st.write("")
        page_link_to("admin", "Manage users and logs in the admin panel")