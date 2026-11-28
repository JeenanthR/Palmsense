import pandas as pd
import plotly.express as px
import streamlit as st

from palmsense import llm, mailer, storage
from palmsense.config import load_settings
from palmsense.ui import empty_state, hero, page_link_to, plotly_layout, result_banner, section, stat


def _improvement_suggestions(users: list[dict], log: list[dict], events: list[dict], settings: dict) -> list[tuple[str, str, str]]:
    """Generate actionable web & biometric improvement suggestions from live system metrics."""
    tips = []
    if log:
        df_l = pd.DataFrame(log)
        total = len(df_l)
        invalid_rate = (df_l["outcome"] == "Invalid Image").sum() / total
        fail_rate = (df_l["outcome"] == "Authentication Failed").sum() / total
        avg_ms = df_l["duration_ms"].dropna().mean() if df_l["duration_ms"].notna().any() else 0
        if invalid_rate > 0.20:
            tips.append(("High invalid image rate",
                         f"{invalid_rate * 100:.0f}% of verification attempts failed quality checks. "
                         "Consider lowering `min_sharpness` in `settings.json` or adding clearer photo lighting guidance.",
                         "warn"))
        if fail_rate > 0.30:
            tips.append(("Elevated authentication failure rate",
                         f"{fail_rate * 100:.0f}% of attempts were rejected. Review your EER threshold calibration on the Evaluation page.",
                         "warn"))
        if avg_ms > 500:
            tips.append(("Latency optimisation",
                         f"Mean verification latency is {avg_ms:.0f} ms. Reducing `max_side` in `settings.json` can speed up processing.",
                         "info"))

    cal_on = settings.get("matching", {}).get("calibrated_on", "")
    if "synthetic" in cal_on.lower():
        tips.append(("Calibrate on a real dataset",
                     "Thresholds are currently calibrated on the synthetic test set. Run Dashboard → Evaluation on real participant photos before final deployment.",
                     "warn"))

    if not llm.is_online():
        tips.append(("Enable the Gemini API",
                     "GEMINI_API_KEY is not set; reports and Ask PalmSense are using the offline template engine. Add a key in `.env` for full AI responses.",
                     "info"))

    if not mailer.is_configured():
        tips.append(("Configure email (SMTP)",
                     "SMTP credentials are not configured in `.env`. Add them so users can receive reports directly in their inbox.",
                     "info"))

    no_email = sum(not u.get("email") for u in users)
    if users and no_email > 0:
        tips.append(("Encourage profile completion",
                     f"{no_email} of {len(users)} user(s) have not added an email address yet. Remind users to complete their Profile for report delivery.",
                     "info"))

    if not tips:
        tips.append(("System running optimally",
                     "All services (Gemini AI, SMTP, biometric calibration and quality rates) look healthy.",
                     "ok"))
    return tips


def render():
    hero(
        "Administration",
        "Admin panel",
        "Manage users, monitor activity, inspect web analytics, and review automated improvement suggestions.",
    )

    auth_user = st.session_state.get("auth_user")
    auth_role = st.session_state.get("auth_role")
    if not auth_user or auth_role != "admin":
        result_banner(
            "fail",
            "Admin access required",
            "Only administrators can access the database and Admin Panel. Normal users are restricted for privacy.",
        )
        page_link_to("home", "Return to home")
        return

    settings = load_settings()
    users = storage.list_users()
    events = storage.read_activity()
    log = storage.read_log()
    stats = storage.db_stats()

    t_insights, t_users, t_activity, t_analytics = st.tabs([
        "Analysis and suggestions",
        "Users and management",
        "Activity log",
        "Biometric auth audit",
    ])

    # ------------------------------------------------- Insights & Suggestions
    with t_insights:
        c1, c2, c3, c4, c5 = st.columns(5)
        with c1:
            stat("Total users", str(stats["users"]))
        with c2:
            stat("Palm readings", str(stats["readings"]))
        with c3:
            stat("Chat Q&As", str(stats["chats"]))
        with c4:
            stat("Auth attempts", str(stats["auth_attempts"]))
        with c5:
            stat("Database size", f"{stats['db_size_kb']} KB")

        section("Improvement suggestions",
                "Recommendations generated from live usage, auth logs and configuration.")
        for title, desc, kind in _improvement_suggestions(users, log, events, settings):
            if kind == "warn":
                st.warning(f"**{title}:** {desc}")
            elif kind == "ok":
                st.success(f"**{title}:** {desc}")
            else:
                st.info(f"**{title}:** {desc}")

        section("System health and services")
        h1, h2, h3, h4 = st.columns(4)
        with h1:
            stat("Gemini AI", "Online" if llm.is_online() else "Offline", "API key status")
        with h2:
            stat("SMTP email", "Configured" if mailer.is_configured() else "Not set", ".env credentials")
        with h3:
            stat("Template crypto", "Fernet AES", "Active in storage")
        with h4:
            stat("Decision method", settings["matching"]["decision_method"].title(),
                 f"thr {settings['matching']['thresholds'][settings['matching']['decision_method']]}")

        col_a, col_b = st.columns(2, gap="large")
        with col_a:
            with st.container(key="ps-box-admin-activity"):
                section("User activity breakdown")
                if events:
                    df_e = pd.DataFrame(events)
                    counts = df_e["event_type"].value_counts().reset_index()
                    counts.columns = ["event_type", "count"]
                    fig_act = px.bar(counts, x="event_type", y="count", color="event_type")
                    fig_act.update_layout(**plotly_layout(height=300, showlegend=False))
                    st.plotly_chart(fig_act, width="stretch")
                else:
                    empty_state("Empty", "No activity events yet", "Logins, signups, readings and chat actions will appear here.")

        with col_b:
            with st.container(key="ps-box-admin-outcomes"):
                section("Auth outcomes (password and biometrics)")
                if log:
                    df_l = pd.DataFrame(log)
                    oc = df_l["outcome"].value_counts().reset_index()
                    oc.columns = ["outcome", "count"]
                    fig_oc = px.pie(
                        oc,
                        names="outcome",
                        values="count",
                        color="outcome",
                        color_discrete_map={
                            "Authentication Successful": "#3DC58B",
                            "Authentication Failed": "#EE6B64",
                            "Invalid Image": "#E2A93B",
                        },
                    )
                    fig_oc.update_layout(**plotly_layout(height=300))
                    st.plotly_chart(fig_oc, width="stretch")
                else:
                    empty_state("Empty", "No authentication attempts yet", "Password and biometric sign-in metrics will appear here.")

    # ------------------------------------------------------------------ Users
    with t_users:
        c1, c2, c3, c4 = st.columns(4)
        with c1:
            stat("Total accounts", str(len(users)))
        with c2:
            stat("Admins", str(sum(u.get("role") == "admin" for u in users)))
        with c3:
            stat("With email", str(sum(bool(u.get("email")) for u in users)))
        with c4:
            stat("Biometrics enrolled", str(sum((u.get("n_samples") or 0) > 0 for u in users)))

        section("Registered users")
        if users:
            df_u = pd.DataFrame(users)
            df_u["password"] = df_u["has_password"].map({1: "Yes", 0: "No"})
            df_u["biometrics"] = df_u["n_samples"].apply(lambda n: f"{n} samples" if n else "Not enrolled")
            cols = ["user_id", "role", "email", "hand_side", "biometrics", "password", "created_at"]
            st.dataframe(df_u[cols], hide_index=True, width="stretch")
            st.download_button("Export users (.csv)", df_u[cols].to_csv(index=False),
                               file_name="palmsense_users.csv", mime="text/csv")
        else:
            st.info("No users registered yet.")

        section("Manage user account and roles")
        other_users = [u["user_id"] for u in users if u["user_id"] != auth_user]
        if not other_users:
            st.caption("No other accounts available to manage.")
        else:
            with st.container(key="ps-box-admin-manage"):
                col_sel, col_role, col_del = st.columns([2, 1.3, 1.3])
                uid_sel = col_sel.selectbox("Select user", other_users, key="admin_manage_uid")
                sel_rec = next((u for u in users if u["user_id"] == uid_sel), {})
                new_role = "user" if sel_rec.get("role") == "admin" else "admin"
                if col_role.button(f"Set role: {new_role}", width="stretch"):
                    storage.update_user_role(uid_sel, new_role)
                    storage.log_activity(auth_user, "admin_role_change", f"{uid_sel} -> {new_role}", role="admin")
                    st.success(f"Updated {uid_sel} role to {new_role}.")
                    st.rerun()
                if col_del.button("Delete user and data", type="primary", width="stretch"):
                    if storage.delete_user(uid_sel):
                        storage.log_activity(auth_user, "admin_delete_user", f"Deleted {uid_sel}", role="admin")
                        result_banner("ok", "User deleted", f"Removed {uid_sel} and all associated templates/history.")
                        st.rerun()

    # --------------------------------------------------------------- Activity
    with t_activity:
        if not events:
            empty_state("Empty", "No user activity recorded yet",
                        "Logins, logouts, signups, readings and emails will appear here.")
        else:
            df_e = pd.DataFrame(events)
            c1, c2, c3, c4 = st.columns(4)
            with c1:
                stat("Total events", str(len(df_e)))
            with c2:
                stat("Logins", str((df_e["event_type"] == "login").sum()))
            with c3:
                stat("Logouts", str((df_e["event_type"] == "logout").sum()))
            with c4:
                stat("Readings / emails", str(df_e["event_type"].isin(["palm_reading", "report_emailed"]).sum()))

            st.write("")
            f1, f2 = st.columns(2)
            all_uids = ["All"] + sorted(df_e["user_id"].unique().tolist())
            all_types = ["All"] + sorted(df_e["event_type"].unique().tolist())
            sel_uid = f1.selectbox("Filter by user", all_uids, key="act_uid_filter")
            sel_type = f2.selectbox("Filter by action", all_types, key="act_type_filter")

            filtered = df_e
            if sel_uid != "All":
                filtered = filtered[filtered["user_id"] == sel_uid]
            if sel_type != "All":
                filtered = filtered[filtered["event_type"] == sel_type]

            act_cols = ["event_id", "timestamp", "user_id", "role", "event_type", "detail"]
            st.dataframe(filtered[act_cols], hide_index=True, width="stretch")
            b_exp, b_clr = st.columns(2)
            b_exp.download_button("Export activity log (.csv)", filtered[act_cols].to_csv(index=False),
                                  file_name="palmsense_activity.csv", mime="text/csv", width="stretch")
            if b_clr.button("Clear activity log", key="admin_clear_activity", width="stretch"):
                storage.clear_activity()
                result_banner("ok", "Activity log cleared", "All activity events were removed.")
                st.rerun()

    # -------------------------------------------------------------- Analytics
    with t_analytics:
        section("Recent authentication audit log")
        if log:
            df_l = pd.DataFrame(log)
            log_cols = ["attempt_id", "user_id", "timestamp", "method", "score", "threshold", "outcome", "reason", "duration_ms"]
            st.dataframe(df_l[log_cols], hide_index=True, width="stretch")
            b_exp, b_clr = st.columns(2)
            b_exp.download_button("Export auth log (.csv)", df_l[log_cols].to_csv(index=False),
                                  file_name="palmsense_auth_log.csv", mime="text/csv", width="stretch")
            if b_clr.button("Clear authentication log", key="admin_clear_auth_log", width="stretch"):
                storage.clear_log()
                result_banner("ok", "Auth log cleared", "All authentication log entries were removed.")
                st.rerun()
        else:
            empty_state("Empty", "No authentication attempts recorded yet", "Sign-in attempts will be listed here.")

        st.write("")
        page_link_to("dashboard", "Open full FAR / FRR evaluation and threshold calibration")