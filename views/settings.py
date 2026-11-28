import json

import streamlit as st

from palmsense import i18n, storage
from palmsense.ui import hero, page_link_to, result_banner, section


def render():
    hero(
        "Preferences",
        "Settings",
        "Default reading language, account security, and control over your personal data.",
    )

    auth_user = st.session_state.get("auth_user")
    prof = storage.get_profile(auth_user) if auth_user else {}
    cur_lang = st.session_state.get("default_lang", prof.get("default_lang", "en"))

    # ---------------- Appearance & language ---------------- #
    section("Appearance and language", "Switch between dark and light mode from the toggle at the top of the sidebar.")
    with st.container(key="ps-box-appearance"):
        chosen_lang = st.selectbox(
            "Default palm reading language",
            list(i18n.LANGUAGES),
            index=list(i18n.LANGUAGES).index(cur_lang) if cur_lang in i18n.LANGUAGES else 0,
            format_func=i18n.LANGUAGES.get,
            key="settings_lang_select",
        )
        if chosen_lang != cur_lang:
            st.session_state["default_lang"] = chosen_lang
            if auth_user:
                storage.upsert_profile(auth_user, theme_pref=st.session_state.get("theme_pref", "dark"),
                                       default_lang=chosen_lang)
                storage.log_activity(auth_user, "settings_updated", f"lang={chosen_lang}",
                                     role=st.session_state.get("auth_role", "user"))
            st.rerun()

    if not auth_user:
        st.write("")
        st.info("Sign in to manage account security, export your history, or delete your data.")
        page_link_to("auth", "Sign in or create account")
        return

    user = storage.get_user(auth_user) or {}
    role = user.get("role", "user")

    # ---------------- Security ---------------- #
    section("Account and security", "Change your password or manage palm biometrics.")
    sec_l, sec_r = st.columns([1.4, 1], gap="large")
    with sec_l:
        with st.container(key="ps-box-security"):
            with st.form("settings_pw_form"):
                st.markdown("**Change or set account password**")
                pw1 = st.text_input("New password (min 6 characters)", type="password")
                pw2 = st.text_input("Confirm new password", type="password")
                if st.form_submit_button("Update password", type="primary"):
                    if len(pw1) < 6:
                        result_banner("warn", "Password too short", "Use at least 6 characters.")
                    elif pw1 != pw2:
                        result_banner("warn", "Passwords do not match", "Please re-enter matching passwords.")
                    else:
                        storage.set_user_password(auth_user, pw1)
                        storage.log_activity(auth_user, "password_updated", "Password updated in Settings", role=role)
                        st.success("Password updated successfully.")
    with sec_r:
        with st.container(key="ps-box-biometrics"):
            st.markdown("**Palm biometrics**")
            st.caption("To enroll or update your palm biometrics, open the Account page.")
            page_link_to("auth", "Manage biometrics")

    # ---------------- Privacy & Data ---------------- #
    section("Privacy and your data", "Full control over saved readings, chat history and your account.")
    c1, c2, c3 = st.columns(3, gap="medium")
    with c1:
        with st.container(key="ps-box-export"):
            st.markdown("**Export my data**")
            st.caption("Download your profile, palm readings, chat history and activity as JSON.")
            export_json = json.dumps(storage.export_user_data(auth_user), indent=2, default=str)
            st.download_button(
                "Download data (.json)",
                export_json,
                file_name=f"palmsense_data_{auth_user}.json",
                mime="application/json",
                width="stretch",
            )
    with c2:
        with st.container(key="ps-box-clear"):
            st.markdown("**Clear my history**")
            st.caption("Permanently remove all saved palm readings and Ask PalmSense chats.")
            if st.button("Clear readings and chats", width="stretch"):
                storage.delete_user_readings(auth_user)
                storage.delete_user_chats(auth_user)
                storage.log_activity(auth_user, "history_cleared", "Cleared reading and chat history", role=role)
                st.success("Your reading and chat history has been cleared.")
    with c3:
        with st.container(key="ps-box-delete"):
            st.markdown("**Delete account**")
            st.caption("Withdraw consent and permanently erase your account, templates and history.")
            if role == "admin":
                st.caption("Admin accounts cannot self-delete here.")
            else:
                confirm_del = st.checkbox("Confirm permanent deletion", key="settings_confirm_del")
                if st.button("Delete my account", type="primary", disabled=not confirm_del, width="stretch"):
                    storage.delete_user(auth_user)
                    for k in ("auth_user", "verified_user", "auth_method", "auth_role", "reading", "chat_history"):
                        st.session_state.pop(k, None)
                    st.success("Account deleted.")
                    st.rerun()