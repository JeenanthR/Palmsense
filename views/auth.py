import re
import time

import plotly.graph_objects as go
import streamlit as st

from palmsense import storage
from palmsense.config import load_settings
from palmsense.matching import build_template, compare, decide
from palmsense.pipeline import analyze_palm
from palmsense.ui import (
    PHOTO_TIPS,
    hero,
    image_input,
    multi_palm_input,
    page_link_to,
    pill,
    plotly_layout,
    result_banner,
    section,
    stage_gallery,
    stat,
)

ID_PATTERN = re.compile(r"^[A-Za-z0-9_-]{3,20}$")
EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
MIN_PASSWORD_LEN = 6
OK, FAIL, INVALID = "Authentication Successful", "Authentication Failed", "Invalid Image"


def sign_out():
    uid = st.session_state.get("auth_user") or st.session_state.get("verified_user")
    role = st.session_state.get("auth_role", "user")
    if uid:
        storage.log_activity(uid, "logout", "Signed out", role=role)
    for k in ("auth_user", "verified_user", "auth_method", "auth_role"):
        st.session_state.pop(k, None)


def _set_signed_in(user_id: str, method: str):
    user = storage.get_user(user_id)
    prof = storage.get_profile(user_id)
    role = user.get("role", "user") if user else "user"
    st.session_state["auth_user"] = user_id
    st.session_state["verified_user"] = user_id
    st.session_state["auth_method"] = method
    st.session_state["auth_role"] = role
    st.session_state["theme_pref"] = prof.get("theme_pref", "system")
    st.session_state["default_lang"] = prof.get("default_lang", "en")
    event = "signup" if method == "signup" else "login"
    storage.log_activity(user_id, event, f"Signed in via {method}", role=role)


def _gauge(score: float, thr: float, method: str):
    fig = go.Figure(go.Indicator(
        mode="gauge+number", value=score, number={"valueformat": ".3f", "font": {"size": 42}},
        title={"text": f"{method} similarity score", "font": {"size": 14}},
        gauge={"axis": {"range": [0, 1]}, "bar": {"color": "#4F83F0", "thickness": 0.3},
               "steps": [{"range": [0, thr], "color": "rgba(238,107,100,.22)"},
                         {"range": [thr, 1], "color": "rgba(61,197,139,.22)"}],
               "threshold": {"line": {"color": "#8A94A6", "width": 4}, "thickness": 0.9, "value": thr}}))
    fig.update_layout(**plotly_layout(height=250, margin=dict(l=25, r=25, t=50, b=10)))
    return fig


def _render_signed_in(user_id: str, settings: dict):
    user = storage.get_user(user_id)
    method = st.session_state.get("auth_method", "biometrics")
    role = (user or {}).get("role", "user")
    role_badge = " · Administrator" if role == "admin" else ""
    result_banner("ok", f"Signed in as {user_id}{role_badge}",
                  f"Full palm reading and Ask PalmSense are unlocked (signed in via {method}).")

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        stat("Account ID", user_id, f"role: {role}")
    with c2:
        email = (user or {}).get("email") or "Not set"
        stat("Email", email if len(email) <= 22 else email[:19] + "…", "for report delivery")
    with c3:
        n_samp = (user or {}).get("n_samples") or 0
        hand = user["hand_side"].title() if user and n_samp else "Not enrolled"
        stat("Enrolled palm", hand, f"{n_samp} samples" if n_samp else "password only")
    with c4:
        has_pw = bool(user and user.get("password_hash"))
        if has_pw and n_samp:
            lm = "Password + biometrics"
        elif has_pw:
            lm = "Password only"
        else:
            lm = "Biometrics only"
        stat("Login methods", lm, "active")

    section("Quick actions")
    if role == "admin":
        a, b, c, d = st.columns(4)
        with d:
            page_link_to("admin", "Open admin panel")
    else:
        a, b, c = st.columns(3)
    with a:
        page_link_to("reading", "Go to palm reading")
    with b:
        page_link_to("chat", "Open Ask PalmSense")
    with c:
        if st.button("Sign out", width="stretch"):
            sign_out()
            st.rerun()

    st.write("")
    with st.expander("Update email address (for receiving reports)"):
        with st.form("update_email_form"):
            new_email = st.text_input("Email address", value=(user or {}).get("email") or "", placeholder="you@example.com").strip()
            if st.form_submit_button("Save email", type="primary"):
                if not EMAIL_PATTERN.match(new_email):
                    result_banner("warn", "Invalid email", "Please enter a valid email address.")
                else:
                    storage.update_user_email(user_id, new_email)
                    st.success("Email updated.")
                    st.rerun()

    if user and (user.get("n_samples") or 0) == 0:
        section("Enroll palm biometrics",
                "This account uses password login only. Add 3 or more photos of one palm to enable biometric sign-in.")
        with st.container(key="ps-box-enroll-bio"):
            hand_add = st.radio("Which hand will you enroll?", ["right", "left"], horizontal=True, key="add_bio_hand",
                                format_func=lambda h: f"{h.title()} hand")
            st.caption(PHOTO_TIPS)
            images_add = multi_palm_input("add_bio")
        if st.button(f"Save palm biometrics ({len(images_add)} photo(s))", type="primary", disabled=len(images_add) < 3):
            results = [(name, analyze_palm(data, hand_add, settings)) for name, data in images_add]
            valid = [r for _, r in results if r.ok]
            if len(valid) < 3:
                result_banner("fail", "Biometric enrollment failed",
                              f"Only {len(valid)} valid photo(s). Need at least 3 valid photos of the same palm.")
            else:
                sides = {r.info["thumb_side"] for r in valid if r.info["thumb_source"] == "detected"}
                if len(sides) > 1:
                    result_banner("fail", "Mixed hands detected", "Use the same palm in every photo.")
                else:
                    thumb_side = sides.pop() if sides else hand_add
                    template = build_template([r.vectors for r in valid])
                    storage.update_user_template(user_id, hand_add, thumb_side, len(valid), template)
                    st.session_state["add_bio_caps"] = []
                    storage.log_activity(user_id, "biometrics_enrolled", f"Enrolled {hand_add} palm ({len(valid)} samples)", role=role)
                    st.success("Palm biometrics enrolled. You can now sign in with either password or palm biometrics.")
                    st.rerun()

    if user and not user.get("password_hash"):
        section("Add a password",
                "You enrolled with palm biometrics only. Set a password so you can also sign in with it.")
        with st.form("add_password_form"):
            pw1 = st.text_input("New password (min 6 characters)", type="password")
            pw2 = st.text_input("Confirm password", type="password")
            if st.form_submit_button("Save password", type="primary"):
                if len(pw1) < MIN_PASSWORD_LEN:
                    result_banner("warn", "Password too short", f"Use at least {MIN_PASSWORD_LEN} characters.")
                elif pw1 != pw2:
                    result_banner("warn", "Passwords do not match", "Re-enter matching passwords.")
                else:
                    storage.set_user_password(user_id, pw1)
                    st.success("Password saved. You can now sign in with either your password or palm biometrics.")
                    st.rerun()


def _render_sign_in(settings: dict):
    m = settings["matching"]
    mode = st.radio("Sign-in method", ["Palm biometrics", "Password"], horizontal=True, key="signin_mode")

    if mode == "Password":
        _, mid, _ = st.columns([1, 1.6, 1])
        with mid:
            with st.container(key="ps-box-pw-signin"):
                st.markdown("**Sign in with your password**")
                with st.form("password_signin_form"):
                    user_id = st.text_input("User ID", placeholder="e.g. S01").strip()
                    password = st.text_input("Password", type="password")
                    submitted = st.form_submit_button("Sign in", type="primary", width="stretch")
            if submitted:
                ok, msg = storage.authenticate_password(user_id, password)
                if ok:
                    _set_signed_in(user_id, "password")
                    st.rerun()
                else:
                    result_banner("fail", FAIL, msg)
        return

    # Biometric sign in
    left, right = st.columns([1, 1.2], gap="large")
    with left:
        with st.container(key="ps-box-bio-claim"):
            section("Claim your account")
            users = [u["user_id"] for u in storage.list_users()]
            user_id = st.text_input("User ID", placeholder="e.g. S01", key="bio_signin_uid").strip()
            if users:
                st.caption("Registered IDs: " + ", ".join(users[:15]))
            st.info(f"Decision rule: **{m['decision_method']}** score ≥ **{m['thresholds'][m['decision_method']]}** → sign in.")
    with right:
        with st.container(key="ps-box-bio-photo"):
            section("Fresh palm photo")
            st.caption(PHOTO_TIPS)
            data = image_input("Image source", "auth_bio")

    if not st.button("Sign in with palm biometrics", type="primary", width="stretch", disabled=data is None):
        return

    t0 = time.perf_counter()
    user = storage.get_user(user_id) if user_id else None
    if user is None:
        aid = storage.log_attempt(user_id or "(empty)", FAIL, "Unknown user ID")
        result_banner("fail", FAIL, f"Unknown user ID '{user_id}'. Please sign up first. (Attempt {aid})")
        return
    template = storage.load_template(user_id)
    if template is None:
        aid = storage.log_attempt(user_id, FAIL, "No template stored")
        result_banner("fail", FAIL, f"No biometric template found for '{user_id}'. (Attempt {aid})")
        return

    with st.spinner("Verifying palm biometrics…"):
        r = analyze_palm(data, user["hand_side"], settings)
    if not r.ok:
        ms = (time.perf_counter() - t0) * 1000
        aid = storage.log_attempt(user_id, INVALID, r.reason, duration_ms=round(ms, 1))
        result_banner("warn", INVALID, f"{r.reason} (Attempt {aid})")
        return

    if r.info["thumb_source"] == "detected" and user["thumb_side"] and r.info["thumb_side"] != user["thumb_side"]:
        ms = (time.perf_counter() - t0) * 1000
        reason = f"Wrong hand - this account enrolled the {user['hand_side']} hand."
        aid = storage.log_attempt(user_id, INVALID, reason, duration_ms=round(ms, 1))
        result_banner("warn", INVALID, f"{reason} (Attempt {aid})")
        return

    scores = compare(r.vectors, template, m)
    accepted, score, thr, method = decide(scores, m)
    ms = (time.perf_counter() - t0) * 1000
    outcome = OK if accepted else FAIL
    aid = storage.log_attempt(user_id, outcome, "", method, score, thr, scores["lines"], scores["lbp"], round(ms, 1))

    if accepted:
        _set_signed_in(user_id, "biometrics")
        result_banner("ok", OK, f"Welcome back, {user_id}. Score {score:.3f} ≥ {thr:.3f} · {ms:.0f} ms · {aid}")
        st.plotly_chart(_gauge(score, thr, method.title()), width="stretch")
        page_link_to("reading", "Continue to palm reading")
    else:
        result_banner("fail", FAIL, f"Score {score:.3f} < threshold {thr:.3f}. Palm does not match {user_id}. · {aid}")
        st.plotly_chart(_gauge(score, thr, method.title()), width="stretch")


def _render_sign_up(settings: dict):
    st.markdown("Create an account with a **password** and **palm biometrics** (at least 3 photos of the same palm). "
                "Once registered, you can sign in using either method.")
    left, right = st.columns([1, 1.25], gap="large")
    with left:
        with st.container(key="ps-box-signup-account"):
            section("1 · Account, email and password")
            user_id = st.text_input("User ID (3-20 chars, e.g. S01 or alex_07)", max_chars=20, key="signup_uid").strip()
            email = st.text_input("Email address (for sending your reports)", placeholder="e.g. alex@example.com", key="signup_email").strip()
            pw1 = st.text_input("Password (min 6 characters)", type="password", key="signup_pw1")
            pw2 = st.text_input("Confirm password", type="password", key="signup_pw2")
            hand = st.radio("Which hand will you enroll?", ["right", "left"], horizontal=True, key="signup_hand",
                            format_func=lambda h: f"{h.title()} hand")
            consent = st.checkbox("I consent to storing my email, password hash, and encrypted palm template", key="signup_consent")

    with right:
        with st.container(key="ps-box-signup-palm"):
            section("2 · Palm biometrics (minimum 3 photos)")
            st.caption(PHOTO_TIPS)
            images = multi_palm_input("signup")

    st.write("")
    if not st.button(f"Create account and enroll ({len(images)} photo(s))", type="primary", width="stretch"):
        return

    if not ID_PATTERN.match(user_id or ""):
        result_banner("warn", "Invalid user ID", "Use 3-20 letters, numbers, '_' or '-'.")
        return
    if storage.user_exists(user_id):
        result_banner("warn", "User ID already exists", "Choose a different ID or sign in instead.")
        return
    if not EMAIL_PATTERN.match(email or ""):
        result_banner("warn", "Invalid email", "Enter a valid email address so we can send your reading reports.")
        return
    if len(pw1) < MIN_PASSWORD_LEN:
        result_banner("warn", "Password too short", f"Use at least {MIN_PASSWORD_LEN} characters.")
        return
    if pw1 != pw2:
        result_banner("warn", "Passwords do not match", "Please re-enter matching passwords.")
        return
    if not consent:
        result_banner("warn", "Consent required", "Please tick the consent box to create your account.")
        return
    if len(images) < 3:
        result_banner("warn", "Not enough photos", f"You provided {len(images)}. At least 3 photos of the same palm are required.")
        return

    results = []
    with st.status("Running biometric enrollment pipeline…", expanded=False) as status:
        for name, data in images:
            st.write(f"Processing {name}")
            results.append((name, analyze_palm(data, hand, settings)))
        status.update(label="Pipeline finished", state="complete")

    cols = st.columns(min(len(results), 5))
    for i, (name, r) in enumerate(results):
        with cols[i % len(cols)]:
            if r.ok:
                st.image(r.stages["4. Palm ROI"], width="stretch")
                st.markdown(f"{pill('Valid', 'ok')} `{name}`", unsafe_allow_html=True)
            else:
                st.markdown(f"{pill('Rejected', 'no')} `{name}`", unsafe_allow_html=True)
                st.caption(r.reason)

    valid = [r for _, r in results if r.ok]
    if len(valid) < 3:
        result_banner("fail", "Sign up not completed",
                      f"Only {len(valid)} valid photo(s). Need at least 3 valid photos of the same palm.")
        return

    sides = {r.info["thumb_side"] for r in valid if r.info["thumb_source"] == "detected"}
    if len(sides) > 1:
        result_banner("fail", "Mixed hands detected",
                      "Some photos look like a left hand and some like a right hand. Use the same palm in every photo.")
        return
    thumb_side = sides.pop() if sides else ("right" if hand == "right" else "left")

    template = build_template([r.vectors for r in valid])
    storage.save_enrollment(user_id, hand, thumb_side, len(valid), template, password=pw1, email=email)
    st.session_state["signup_caps"] = []
    _set_signed_in(user_id, "signup")

    result_banner("ok", f"Account created — {user_id}",
                  f"Your email ({email}), password and encrypted palm template are saved. Full AI palm reading is now unlocked.")
    st.balloons()
    with st.expander("Enrollment pipeline preview (first sample)"):
        stage_gallery(valid[0].stages, cols=4)
    page_link_to("reading", "Go to palm reading")


def render():
    settings = load_settings()
    hero("Account", "Sign in or create an account",
         "Guest mode gives a limited palm reading preview. Create an account with your email, password and palm "
         "biometrics to unlock dual-palm AI readings, email report delivery and Ask PalmSense.")

    auth_user = st.session_state.get("auth_user")
    if auth_user:
        _render_signed_in(auth_user, settings)
        return

    t_in, t_up = st.tabs(["Sign in", "Create account"])
    with t_in:
        _render_sign_in(settings)
    with t_up:
        _render_sign_up(settings)