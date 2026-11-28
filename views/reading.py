import html
import re
import urllib.parse

import streamlit as st

from palmsense import i18n, llm, mailer, rag, storage
from palmsense.config import load_settings
from palmsense.palm_lines import NAMES, compare_hands, read_palm
from palmsense.pipeline import analyze_palm
from palmsense.ui import (
    PHOTO_TIPS, disclaimer, flow, hero, image_input, page_link_to, pill,
    result_banner, section, stage_gallery,
)

STATUS_PILL = {"Detected": "ok", "Uncertain": "mid", "Not clearly visible": "no"}


def _guest_line_table(feats: dict, lang: str = "en") -> str:
    names = i18n.LINE_NAMES[lang]
    statuses = i18n.STATUS_LABELS[lang]
    rows = ["<div class='ps-table-wrap'><table class='ps-table'>"]
    for key in ("heart", "head", "life", "fate"):
        info = feats["lines"][key]
        rows.append(
            f"<tr><td>{names[key]}</td>"
            f"<td>{pill(statuses[info['status']], STATUS_PILL[info['status']])}</td></tr>")
    rows.append("</table></div>")
    return "".join(rows)


def _render_guest_reading(settings: dict):
    st.info("**Guest mode (limited preview).** Analyse one palm for a quick line-detection preview. "
            "Sign in for dual-palm analysis, the full 8-section Gemini report in English, Sinhala and Tamil, "
            "and the Ask PalmSense assistant.")
    page_link_to("auth", "Sign in or create account for the full reading")

    section("Palm and language")
    c_side, c_lang = st.columns(2)
    with c_side:
        side = st.radio("Palm to preview", ["right", "left"], horizontal=True,
                        format_func=lambda h: f"{h.title()} palm", key="guest_side")
    with c_lang:
        langs = list(i18n.LANGUAGES)
        def_lang = st.session_state.get("default_lang", "en")
        lang = st.radio("Preview language", langs, index=langs.index(def_lang) if def_lang in langs else 0,
                        horizontal=True, format_func=i18n.LANGUAGES.get, key="guest_lang")

    section("Palm photo")
    with st.container(key="ps-box-guest-upload"):
        img_bytes = image_input(f"{side.title()} palm source", "guest_palm")
        if img_bytes:
            st.image(img_bytes, width=220)

    if st.button("Preview palm reading", type="primary", width="stretch", disabled=img_bytes is None):
        with st.spinner("Detecting major palm lines…"):
            a = analyze_palm(img_bytes, side, settings)
        if not a.ok:
            result_banner("warn", f"{side.title()} palm: invalid image", a.reason + " Please replace this photo.")
            st.session_state.pop("guest_reading", None)
            return
        st.session_state["guest_reading"] = {"side": side, "res": read_palm(a)}
        storage.log_activity("guest", "palm_reading", f"Guest preview ({side} palm)", role="guest")

    gr = st.session_state.get("guest_reading")
    if not gr:
        return

    feats = gr["res"]["features"]
    names = i18n.LINE_NAMES[lang]
    section("Line preview", "Sign in for confidence scores, geometry and two-hand comparison.")
    a, b = st.columns([1, 1.1], gap="large")
    with a:
        st.image(gr["res"]["annotated"], caption=f"{gr['side'].title()} palm - preview", width="stretch")
    with b:
        with st.container(key="ps-box-guest-lines"):
            st.markdown(_guest_line_table(feats, lang), unsafe_allow_html=True)
            section(f"Summary ({i18n.LANGUAGES[lang]})")
            shown = 0
            for key in ("heart", "head", "life", "fate"):
                if feats["lines"][key]["status"] == "Detected" and shown < 2:
                    if lang == "en":
                        entries = rag.retrieve(f"{key} line", k=1, line=key)
                        snippet = entries[0]["text"] if entries else i18n.OFFLINE_LINE_SUMMARY["en"][key]
                    else:
                        snippet = i18n.OFFLINE_LINE_SUMMARY[lang][key]
                    st.markdown(f"- **{names[key]}:** {snippet}")
                    shown += 1
            if shown == 0:
                st.caption("No major lines were clearly detected. Try better lighting, or sign in for dual-palm analysis.")

    with st.container(key="ps-box-unlock"):
        st.markdown("<div class='ps-kicker'>Full access</div><div class='ps-plan-title'>Unlock the complete reading</div>"
                    "<ul class='ps-list'>"
                    "<li><b>Dual-palm comparison</b> of symmetry and differences</li>"
                    "<li><b>Full 8-section report</b> with RAG knowledge citations</li>"
                    "<li><b>Confidence bars</b>, line geometry and all 12 pipeline stages</li>"
                    "<li><b>Downloadable report</b> and the Ask PalmSense assistant</li></ul>",
                    unsafe_allow_html=True)
        page_link_to("auth", "Sign in or create account")


def _line_table(feats: dict) -> str:
    rows = ["<div class='ps-table-wrap'><table class='ps-table'>"]
    for key in ("heart", "head", "life", "fate"):
        info = feats["lines"][key]
        a = info.get("attributes", {})
        desc = ", ".join(str(a[k]) for k in ("length", "shape", "clarity", "ending", "slope", "arc") if k in a) or "—"
        bar = int(info["confidence"] * 100)
        rows.append(
            f"<tr><td>{NAMES[key]}</td>"
            f"<td>{pill(info['status'], STATUS_PILL[info['status']])}</td>"
            f"<td style='min-width:95px'><div class='ps-bar'><div class='ps-bar-fill' style='width:{bar}%'></div></div>"
            f"<small>{bar}%</small></td>"
            f"<td style='color:var(--ps-muted);padding-left:10px'>{html.escape(desc)}</td></tr>")
    s = feats["palm_shape"]
    rows.append(f"<tr><td>Palm shape</td><td>{pill(s['element_type'] + ' hand', 'cv')}</td>"
                f"<td></td><td style='color:var(--ps-muted);padding-left:10px'>"
                f"{html.escape(str(s['palm']))} palm, {html.escape(str(s['fingers']))} fingers ({html.escape(str(s['note']))})</td></tr>")
    rows.append("</table></div>")
    return "".join(rows)


def render():
    settings = load_settings()
    hero("AI palm reading", "Read both palms",
         "Upload your left and right palm. Computer vision finds the visible lines, then a palmistry-specialised "
         "model (retrieval-augmented generation) writes a traditional reading. For entertainment only.")
    disclaimer(llm.DISCLAIMER)
    st.write("")
    flow(["Upload palms", "Vision analysis", "Review lines", "AI report"])
    st.caption(PHOTO_TIPS)

    auth_user = st.session_state.get("auth_user")
    if not auth_user:
        _render_guest_reading(settings)
        return

    st.markdown(pill(f"Signed in as {auth_user} · full mode", "ok"), unsafe_allow_html=True)

    section("Step 1 — Upload", "Both hands are needed for the full comparison.")
    cl, cr = st.columns(2, gap="large")
    with cl:
        with st.container(key="ps-box-left"):
            st.markdown("**Left palm**")
            left_bytes = image_input("Left palm source", "left")
            if left_bytes:
                st.image(left_bytes, width=220)
    with cr:
        with st.container(key="ps-box-right"):
            st.markdown("**Right palm**")
            right_bytes = image_input("Right palm source", "right")
            if right_bytes:
                st.image(right_bytes, width=220)

    if st.button("Analyse both palms", type="primary", width="stretch",
                 disabled=not (left_bytes and right_bytes)):
        with st.spinner("Enhancing images and detecting palm lines…"):
            la = analyze_palm(left_bytes, "left", settings)
            ra = analyze_palm(right_bytes, "right", settings)
        bad = [(n, a) for n, a in (("Left", la), ("Right", ra)) if not a.ok]
        if bad:
            for n, a in bad:
                result_banner("warn", f"{n} palm: invalid image", a.reason + " Please replace this photo.")
            st.session_state.pop("reading", None)
            return
        lr, rr = read_palm(la), read_palm(ra)
        st.session_state["reading"] = {
            "left": lr, "right": rr, "left_stages": la.stages, "right_stages": ra.stages,
            "differences": compare_hands(lr["features"], rr["features"]), "report": None,
        }
        st.session_state["chat_history"] = []
        storage.log_activity(
            auth_user,
            "palm_reading",
            "Full dual-palm analysis",
            role=st.session_state.get("auth_role", "user"),
        )

    rd = st.session_state.get("reading")
    if not rd:
        return

    section("Step 2 — Observed lines", "Solid lines are detected; dashed lines with '?' are uncertain.")
    a, b = st.columns(2, gap="large")
    for col, side in ((a, "left"), (b, "right")):
        with col:
            with st.container(key=f"ps-box-result-{side}"):
                st.image(rd[side]["annotated"], caption=f"{side.title()} palm - annotated", width="stretch")
                st.markdown(_line_table(rd[side]["features"]), unsafe_allow_html=True)

    section("Left versus right", "Measured differences between the two hands.")
    with st.container(key="ps-box-diff"):
        for d in rd["differences"]:
            st.markdown(f"- {d}")

    with st.expander("Image-processing stages (left and right)"):
        t1, t2 = st.tabs(["Left palm", "Right palm"])
        with t1:
            stage_gallery(rd["left_stages"], cols=4)
        with t2:
            stage_gallery(rd["right_stages"], cols=4)

    section("Step 3 — AI interpretation",
            "Generate and review your full reading in English, Sinhala and Tamil.")
    reports = rd.setdefault("reports", {})

    b1, b2 = st.columns([1.2, 1])
    with b1:
        if st.button("Generate report in all 3 languages", type="primary", width="stretch"):
            for lang_code in ("en", "si", "ta"):
                with st.spinner(f"Writing {i18n.LANGUAGES[lang_code]} reading…"):
                    rep = llm.generate_report(
                        rd["left"]["features"], rd["right"]["features"], rd["differences"], language=lang_code
                    )
                    reports[lang_code] = rep
                    storage.save_reading(
                        auth_user,
                        rd["left"]["features"],
                        rd["right"]["features"],
                        rd["differences"],
                        rep["markdown"],
                        lang_code,
                        rep["source"],
                    )
            rd["report"] = reports.get("en")
    with b2:
        st.caption("Or generate a single language inside its tab below.")

    tab_en, tab_si, tab_ta = st.tabs(["English", "Sinhala (සිංහල)", "Tamil (தமிழ்)"])
    for tab, lang_code in ((tab_en, "en"), (tab_si, "si"), (tab_ta, "ta")):
        with tab:
            rep = reports.get(lang_code)
            if not rep:
                if st.button(f"Generate {i18n.LANGUAGES[lang_code]} report", key=f"gen_{lang_code}"):
                    with st.spinner(f"Retrieving palmistry knowledge and writing {i18n.LANGUAGES[lang_code]} reading…"):
                        rep = llm.generate_report(
                            rd["left"]["features"], rd["right"]["features"], rd["differences"], language=lang_code
                        )
                        reports[lang_code] = rep
                        storage.save_reading(
                            auth_user,
                            rd["left"]["features"],
                            rd["right"]["features"],
                            rd["differences"],
                            rep["markdown"],
                            lang_code,
                            rep["source"],
                        )
                        if not rd.get("report"):
                            rd["report"] = rep
                    st.rerun()
            if rep:
                st.markdown(pill(f"Generated by: {rep['source']}", "ai"), unsafe_allow_html=True)
                if rep.get("error"):
                    st.caption(f"Online model failed, offline engine used instead: {rep['error'][:200]}")
                with st.container(key=f"ps-box-report-{lang_code}"):
                    st.markdown(rep["markdown"].replace("\n## ", "\n#### ").replace("## ", "#### ", 1))
                with st.expander(f"Knowledge retrieved for this reading (RAG) - {len(rep['knowledge'])} entries"):
                    for e in rep["knowledge"]:
                        st.markdown(f"`{e['id']}` **{e['line']} / {e['section']}** - {e['text']}")
                user_rec = storage.get_user(auth_user)
                prof_rec = storage.get_profile(auth_user)
                user_email = (user_rec or {}).get("email") or ""
                wa_digits = re.sub(r"\D", "", prof_rec.get("whatsapp") or "")
                share_text = f"My PalmSense AI Reading ({i18n.LANGUAGES[lang_code]}):\n\n{rep['markdown'][:900]}"
                wa_url = (
                    f"https://wa.me/{wa_digits}?text={urllib.parse.quote(share_text)}"
                    if wa_digits
                    else f"https://wa.me/?text={urllib.parse.quote(share_text)}"
                )
                tg_url = f"https://t.me/share/url?url={urllib.parse.quote('https://palmsense.app')}&text={urllib.parse.quote(share_text)}"

                dl_col, em_col, wa_col, tg_col = st.columns(4)
                with dl_col:
                    st.download_button(
                        "Download (.md)",
                        rep["markdown"],
                        file_name=f"palm_reading_report_{lang_code}.md",
                        key=f"dl_{lang_code}",
                        width="stretch",
                    )
                with em_col:
                    email_label = f"Email ({user_email})" if user_email else "Email (set in Profile)"
                    if st.button(
                        email_label,
                        key=f"email_{lang_code}",
                        disabled=not user_email,
                        width="stretch",
                    ):
                        ok, msg = mailer.send_report_email(
                            user_email, auth_user, i18n.LANGUAGES[lang_code], rep["markdown"]
                        )
                        if ok:
                            storage.log_activity(
                                auth_user,
                                "report_emailed",
                                f"Sent {lang_code} report to {user_email}",
                                role=st.session_state.get("auth_role", "user"),
                            )
                            result_banner("ok", "Email sent", msg)
                        else:
                            result_banner("warn", "Could not send email", msg)
                with wa_col:
                    st.link_button("WhatsApp", wa_url, width="stretch")
                with tg_col:
                    st.link_button("Telegram", tg_url, width="stretch")

    if reports:
        st.info("Open **Ask PalmSense** in the sidebar to ask questions about this reading.")