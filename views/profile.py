import html
import io
import re
import urllib.parse

import pandas as pd
import streamlit as st
from PIL import Image, ImageOps, UnidentifiedImageError

from palmsense import i18n, storage
from palmsense.ui import empty_state, hero, page_link_to, pill, result_banner, section, stat

EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def _resize_avatar(raw_bytes: bytes) -> bytes | None:
    """Safely decode and resize an uploaded profile photo to a 256x256 PNG."""
    try:
        img = Image.open(io.BytesIO(raw_bytes))
        img = ImageOps.exif_transpose(img).convert("RGB")
        img = ImageOps.fit(img, (256, 256), method=Image.Resampling.LANCZOS)
        buf = io.BytesIO()
        img.save(buf, format="PNG")
        return buf.getvalue()
    except (UnidentifiedImageError, OSError, ValueError):
        return None


def _whatsapp_link(number: str, text: str) -> str:
    digits = re.sub(r"\D", "", number or "")
    q = urllib.parse.quote(text[:1200])
    return f"https://wa.me/{digits}?text={q}" if digits else f"https://wa.me/?text={q}"


def _telegram_link(text: str) -> str:
    q = urllib.parse.quote(text[:1200])
    return f"https://t.me/share/url?url={urllib.parse.quote('https://palmsense.app')}&text={q}"


def render():
    hero(
        "My account",
        "Profile and history",
        "Manage your personal details, profile photo and messaging links, and review your palm reading history.",
    )

    auth_user = st.session_state.get("auth_user")
    if not auth_user:
        result_banner("warn", "Sign in required", "Create an account or sign in to view your profile and history.")
        page_link_to("auth", "Go to sign in")
        return

    user = storage.get_user(auth_user) or {}
    prof = storage.get_profile(auth_user)
    role = user.get("role", "user")
    readings = storage.get_user_readings(auth_user)
    chats = storage.get_user_chats(auth_user)

    # ---------------- Profile header ---------------- #
    with st.container(key="ps-box-profile-head"):
        col_av, col_info = st.columns([1, 3], gap="large")
        with col_av:
            if prof.get("avatar"):
                st.image(prof["avatar"], width=160)
            else:
                initial = html.escape(((prof.get("display_name") or auth_user) or "?")[:1].upper())
                st.markdown(f"<div class='ps-avatar'>{initial}</div>", unsafe_allow_html=True)
        with col_info:
            title_name = prof.get("display_name") or auth_user
            st.markdown(f"### {title_name}  " + pill(f"@{auth_user}", "cv") + (f" {pill('Admin', 'ai')}" if role == "admin" else ""),
                        unsafe_allow_html=True)
            if prof.get("bio"):
                st.write(prof["bio"])
            else:
                st.caption("No bio added yet. Update your details in the Edit profile tab below.")

            socials = prof.get("social_links") or {}
            links_md = []
            if user.get("email"):
                links_md.append(f"Email `{user['email']}`")
            if prof.get("whatsapp"):
                links_md.append(f"WhatsApp `{prof['whatsapp']}`")
            if prof.get("telegram"):
                tg = prof["telegram"].lstrip("@")
                links_md.append(f"[Telegram @{tg}](https://t.me/{tg})")
            for label, key in (("Website", "website"), ("LinkedIn", "linkedin"),
                               ("Instagram", "instagram"), ("GitHub", "github")):
                url = (socials.get(key) or "").strip()
                if url:
                    href = url if url.startswith(("http://", "https://")) else f"https://{url}"
                    links_md.append(f"[{label}]({href})")
            if links_md:
                st.markdown(" · ".join(links_md))

    st.write("")
    s1, s2, s3, s4 = st.columns(4)
    with s1:
        stat("Readings", str(len(readings)), "saved palm readings")
    with s2:
        stat("Chat Q&As", str(len(chats)), "Ask PalmSense")
    with s3:
        n_samp = user.get("n_samples") or 0
        stat("Biometrics", f"{n_samp} samples" if n_samp else "Not enrolled", "palm template")
    with s4:
        stat("Member since", (user.get("created_at") or "")[:10] or "-", "account created")

    st.write("")
    t_edit, t_readings, t_chats, t_activity = st.tabs([
        "Edit profile",
        f"Reading history ({len(readings)})",
        f"Chat history ({len(chats)})",
        "Activity",
    ])

    # ---------------- Edit Profile ---------------- #
    with t_edit:
        c_pic, c_form = st.columns([1, 2], gap="large")
        with c_pic:
            with st.container(key="ps-box-avatar"):
                section("Profile photo")
                up = st.file_uploader("Upload avatar (JPG/PNG)", type=["jpg", "jpeg", "png"], key="prof_avatar_up")
                if up is not None and st.button("Save profile photo", type="primary", width="stretch"):
                    png_bytes = _resize_avatar(up.getvalue())
                    if png_bytes:
                        storage.upsert_profile(auth_user, avatar=png_bytes)
                        storage.log_activity(auth_user, "profile_updated", "Updated profile photo", role=role)
                        st.success("Profile photo saved.")
                        st.rerun()
                    else:
                        result_banner("warn", "Invalid image", "Please upload a valid JPG or PNG image.")
                if prof.get("avatar") and st.button("Remove photo", width="stretch"):
                    storage.upsert_profile(auth_user, clear_avatar=True)
                    st.rerun()

        with c_form:
            section("Details, messaging and social links",
                    "Adding email, WhatsApp or Telegram lets you share your reports directly.")
            with st.form("profile_edit_form"):
                d_name = st.text_input("Display name", value=prof.get("display_name") or "", placeholder="e.g. Alex Perera")
                bio = st.text_area("Short bio", value=prof.get("bio") or "", max_chars=240, height=80,
                                   placeholder="Tell us a little about yourself…")
                email = st.text_input("Email address (for receiving reports)", value=user.get("email") or "",
                                      placeholder="you@example.com")
                m1, m2 = st.columns(2)
                wa = m1.text_input("WhatsApp number (optional, with country code)", value=prof.get("whatsapp") or "",
                                   placeholder="+94771234567")
                tg = m2.text_input("Telegram username (optional)", value=prof.get("telegram") or "",
                                   placeholder="@username")
                s1, s2 = st.columns(2)
                socials = prof.get("social_links") or {}
                ig = s1.text_input("Instagram URL / handle", value=socials.get("instagram", ""), placeholder="https://instagram.com/...")
                li = s2.text_input("LinkedIn URL", value=socials.get("linkedin", ""), placeholder="https://linkedin.com/in/...")
                s3, s4 = st.columns(2)
                gh = s3.text_input("GitHub URL", value=socials.get("github", ""), placeholder="https://github.com/...")
                web = s4.text_input("Website / portfolio", value=socials.get("website", ""), placeholder="https://...")

                if st.form_submit_button("Save profile", type="primary", width="stretch"):
                    clean_email = email.strip()
                    if clean_email and not EMAIL_PATTERN.match(clean_email):
                        result_banner("warn", "Invalid email", "Please enter a valid email address or leave it blank.")
                    else:
                        if clean_email != (user.get("email") or ""):
                            storage.update_user_email(auth_user, clean_email)
                        storage.upsert_profile(
                            auth_user,
                            display_name=d_name,
                            bio=bio,
                            whatsapp=wa,
                            telegram=tg,
                            social_links={
                                "instagram": ig.strip(),
                                "linkedin": li.strip(),
                                "github": gh.strip(),
                                "website": web.strip(),
                            },
                        )
                        storage.log_activity(auth_user, "profile_updated", "Updated profile & social links", role=role)
                        st.success("Profile updated.")
                        st.rerun()

    # ---------------- Reading History ---------------- #
    with t_readings:
        if not readings:
            empty_state("Empty", "No saved palm readings yet", "Analyse both palms on the Palm Reading page to build your history.")
            page_link_to("reading", "Go to palm reading")
        else:
            for r in readings:
                lang_lbl = i18n.LANGUAGES.get(r["language"], r["language"])
                header = f"{r['created_at']} · {lang_lbl} · {r.get('source', '')}"
                with st.expander(header):
                    diffs = r.get("differences") or []
                    if diffs:
                        st.markdown("**Left vs right differences:**")
                        for d in diffs:
                            st.markdown(f"- {d}")
                    st.markdown(r.get("report_markdown") or "")
                    summary_txt = f"My PalmSense Reading ({lang_lbl} - {r['created_at']}):\n\n" + (r.get("report_markdown") or "")[:900]
                    c_dl, c_wa, c_tg = st.columns(3)
                    c_dl.download_button(
                        "Download .md",
                        r.get("report_markdown") or "",
                        file_name=f"palmsense_{r['reading_id']}.md",
                        key=f"hist_dl_{r['reading_id']}",
                        width="stretch",
                    )
                    c_wa.link_button("Share on WhatsApp", _whatsapp_link(prof.get("whatsapp", ""), summary_txt), width="stretch")
                    c_tg.link_button("Share on Telegram", _telegram_link(summary_txt), width="stretch")

    # ---------------- Chat History ---------------- #
    with t_chats:
        if not chats:
            empty_state("Empty", "No Ask PalmSense conversations yet", "Questions you ask about your reading will be saved here.")
            page_link_to("chat", "Open Ask PalmSense")
        else:
            for idx, c in enumerate(chats):
                with st.container(key=f"ps-box-chat-{idx}"):
                    st.caption(f"{c['created_at']} · {c.get('source', '')}")
                    st.markdown(f"**Q:** {c['question']}")
                    st.markdown(f"**A:** {c['answer']}")

    # ---------------- Activity ---------------- #
    with t_activity:
        st.caption("Privacy: this log shows only your own account activity.")
        acts = storage.read_user_activity(auth_user)
        if not acts:
            empty_state("Empty", "No activity recorded yet", "Your logins, readings and profile updates will appear here.")
        else:
            st.dataframe(pd.DataFrame(acts)[["event_id", "timestamp", "event_type", "detail"]], hide_index=True, width="stretch")