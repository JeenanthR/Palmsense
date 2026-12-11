"""
PalmSense - Palm Biometric Authentication + AI Palm Reading

Run:   streamlit run app.py
"""
import streamlit as st

from palmsense import llm, storage
from palmsense.ui import PALM_BIOMETRIC_SVG, inject_css, pill, render_theme_toggle
from views import admin, auth, chat, dashboard, enroll, home, privacy, profile, reading, settings, verify

st.set_page_config(
    page_title="PalmSense",
    page_icon=":material/fingerprint:",
    layout="wide",
    initial_sidebar_state="auto",
)

auth_user = st.session_state.get("auth_user") or st.session_state.get("verified_user")
auth_role = st.session_state.get("auth_role", "user")

if "theme_pref" not in st.session_state:
    saved_pref = storage.get_profile(auth_user).get("theme_pref", "dark") if auth_user else "dark"
    st.session_state["theme_pref"] = "dark" if saved_pref == "system" else saved_pref

p_home = st.Page(home.render, title="Home", icon=":material/home:", default=True)
p_auth = st.Page(auth.render, title="Sign In / Sign Up", icon=":material/login:", url_path="auth")
p_reading = st.Page(reading.render, title="Palm Reading", icon=":material/pan_tool:", url_path="reading")
p_chat = st.Page(chat.render, title="Ask PalmSense", icon=":material/chat:", url_path="chat")
p_profile = st.Page(profile.render, title="Profile & History", icon=":material/person:", url_path="profile")
p_settings = st.Page(settings.render, title="Settings", icon=":material/settings:", url_path="settings")
p_privacy = st.Page(privacy.render, title="Privacy", icon=":material/shield:", url_path="privacy")
p_admin = st.Page(admin.render, title="Admin Panel", icon=":material/admin_panel_settings:", url_path="admin")
p_dash = st.Page(dashboard.render, title="Evaluation & Thresholds", icon=":material/monitoring:", url_path="dashboard")
p_enroll = st.Page(enroll.render, title="Enroll (Demo)", icon=":material/app_registration:", url_path="enroll")
p_verify = st.Page(verify.render, title="Verify (Demo)", icon=":material/fingerprint:", url_path="verify")

st.session_state["_pages"] = {
    "home": p_home, "auth": p_auth, "enroll": p_enroll, "verify": p_verify,
    "reading": p_reading, "chat": p_chat, "profile": p_profile, "settings": p_settings,
    "dashboard": p_dash, "privacy": p_privacy, "admin": p_admin,
}

if auth_user and auth_role == "admin":
    pages = {
        "PalmSense": [p_home, p_auth, p_profile, p_settings],
        "AI Palm Reading": [p_reading, p_chat],
        "Admin & Analytics": [p_admin, p_dash],
        "DIP Demo & Privacy": [p_enroll, p_verify, p_privacy],
    }
elif auth_user:
    pages = {
        "PalmSense": [p_home, p_auth, p_profile, p_settings],
        "AI Palm Reading": [p_reading, p_chat],
        "Information": [p_privacy],
    }
else:
    pages = {
        "PalmSense": [p_home, p_auth, p_settings],
        "AI Palm Reading": [p_reading, p_chat],
        "Information": [p_privacy],
    }
nav = st.navigation(pages)

with st.sidebar:
    st.markdown(
        f"<div class='ps-brand'>"
        f"<div class='ps-brand-logo'>{PALM_BIOMETRIC_SVG}</div>"
        f"<div><div class='ps-brand-name'>PalmSense</div>"
        f"<div class='ps-brand-tag'>Biometrics &amp; AI palmistry</div></div></div>",
        unsafe_allow_html=True,
    )

    render_theme_toggle()
    st.divider()

    if auth_user:
        method = st.session_state.get("auth_method", "biometrics")
        role_pill = pill("Admin", "ai") if auth_role == "admin" else pill("Member", "ok")
        st.markdown(
            f"<div class='ps-user'>"
            f"<div class='u-lbl'>Signed in</div>"
            f"<div class='u-name'>{auth_user} {role_pill}</div>"
            f"<div class='u-meta'>Method: {method}</div></div>",
            unsafe_allow_html=True,
        )
        if st.button("Sign out", width="stretch", key="sidebar_signout"):
            auth.sign_out()
            st.rerun()
    else:
        st.info("Guest session · limited reading")
        st.page_link(p_auth, label="Sign in / Sign up", width="stretch")
    st.write("")

    online = llm.is_online()
    dot_cls = "ps-dot" if online else "ps-dot off"
    status_txt = "AI model: Gemini online" if online else "AI model: offline mode"
    st.markdown(
        f"<div class='ps-status'><span class='{dot_cls}'></span>{status_txt}</div>",
        unsafe_allow_html=True,
    )

inject_css(st.session_state["theme_pref"])
nav.run()