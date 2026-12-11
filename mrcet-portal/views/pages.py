"""All portal pages. Each function draws one page for the logged-in user."""
import datetime
import pathlib

import altair as alt
import pandas as pd
import streamlit as st

from . import ui
from .ui import esc, rupees

TODAY = datetime.date.today()
DAY = TODAY.strftime("%a")


def ask_ai(question):
    """Jump to the AI Assistant page with a question ready to send."""
    st.session_state.pending_q = question
    st.session_state.nav = "AI Assistant"


def ask_buttons(questions, key):
    cols = st.columns(len(questions))
    for i, (col, q) in enumerate(zip(cols, questions)):
        col.button("✨ " + q, key=f"{key}{i}", on_click=ask_ai, args=(q,), width="stretch")


def fmt_date(s):
    return datetime.date.fromisoformat(s).strftime("%d %b %Y")


# ======================= shared pieces =======================
def attendance_chart(s):
    df = pd.DataFrame([{"Subject": k, "Attendance %": v["percent"]} for k, v in s["attendance"].items()])
    df["Status"] = df["Attendance %"].map(lambda p: "Safe (75%+)" if p >= 75 else ("Condonation (65-74%)" if p >= 65 else "Detained (<65%)"))
    bars = alt.Chart(df).mark_bar(cornerRadiusEnd=6, size=26).encode(
        x=alt.X("Attendance %:Q", scale=alt.Scale(domain=[0, 100])),
        y=alt.Y("Subject:N", sort="-x", title=None),
        color=alt.Color("Status:N", scale=alt.Scale(domain=["Safe (75%+)", "Condonation (65-74%)", "Detained (<65%)"],
                                                    range=[ui.GREEN, ui.AMBER, ui.RED]), legend=alt.Legend(orient="bottom", title=None)),
        tooltip=["Subject", "Attendance %", "Status"])
    rule = alt.Chart(pd.DataFrame({"x": [75]})).mark_rule(strokeDash=[6, 4], color=ui.INK).encode(x=alt.X("x:Q", title="Attendance % (dashed line = 75% rule)"))
    st.altair_chart((bars + rule).properties(height=60 + 42 * len(df)), width="stretch")


def classes_needed(attended, held, target=0.75):
    """How many more classes in a row are needed to reach the target."""
    n = 0
    while held and (attended + n) / (held + n) < target and n < 200:
        n += 1
    return n


def timetable_html(app, section, highlight_today=True):
    sec = app.sections[section]
    head = "".join(f"<th>{esc(p)}</th>" for p in app.data["periods"])
    rows = []
    for day, subs in sec["timetable"].items():
        cells = "".join(f'<td class="{"lab" if "Lab" in s or "Seminar" in s else ("crt" if "CRT" in s else "")}">{esc(s)}</td>' for s in subs)
        rows.append(f'<tr class="{"today" if highlight_today and day == DAY else ""}"><th>{day}</th>{cells}</tr>')
    return f'<div style="overflow-x:auto"><table class="tt"><tr><th></th>{head}</tr>{"".join(rows)}</table></div>'


def today_classes(app, section):
    subs = app.sections[section]["timetable"].get(DAY)
    if not subs:
        return '<span class="muted">No classes today (Sunday). Enjoy the break!</span>'
    return ui.list_items([(p, esc(s)) for p, s in zip(app.data["periods"], subs)])


def circulars_html(app, limit=None):
    rows = app.data["circulars"][:limit] if limit else app.data["circulars"]
    return ui.list_items([(fmt_date(c["date"]), f'<span class="chip">{esc(c["category"])}</span> {esc(c["title"])}<br><span class="muted">{esc(c["no"])}</span>') for c in rows])


def fee_block(s):
    fee = s["fee"]
    c1, c2, c3 = st.columns(3)
    ui.stat(c1, "Total fee " + fee["academic_year"], rupees(fee["total"]), "Tuition + other heads")
    ui.stat(c2, "Paid", rupees(fee["paid"]), f"{len(fee['payments'])} payments", ui.GREEN)
    ui.stat(c3, "Balance due", rupees(fee["due"]), "Due by " + fmt_date(fee["due_date"]) if fee["due"] else "All clear", ui.RED if fee["due"] else ui.GREEN)
    st.write("")
    if fee["due"]:
        ui.alert(f"<b>{rupees(fee['due'])}</b> is pending. Pay before <b>{fmt_date(fee['due_date'])}</b> through the official MRCET fee portal "
                 "(link on mrcet.com) to avoid late fee and hall-ticket issues.", "amber")
    else:
        ui.alert("All fees for this academic year are paid. 🎉", "green")
    a, b = st.columns([1, 1.3])
    with a:
        st.markdown("##### Fee breakdown")
        st.dataframe(pd.DataFrame([{"Head": i["head"], "Amount": rupees(i["amount"])} for i in fee["items"]]), hide_index=True, width="stretch")
        if fee["scholarship"]:
            st.markdown(f'<span class="chip green">{esc(fee["scholarship"])}</span>', unsafe_allow_html=True)
    with b:
        st.markdown("##### Payment history")
        if fee["payments"]:
            st.dataframe(pd.DataFrame([{"Date": fmt_date(p["date"]), "Amount": rupees(p["amount"]), "Mode": p["mode"], "Receipt no.": p["receipt"]} for p in fee["payments"]]),
                         hide_index=True, width="stretch")
        else:
            st.caption("No payments yet.")


def results_block(app, s):
    marks = pd.DataFrame([{"Subject": k, "Mid-I (30)": v["mid1"], "Mid-II (30)": v["mid2"], "Assignment (10)": v["assignment"], "Internal (40)": v["internal_total"]}
                          for k, v in s["marks"].items()])
    st.markdown("##### Internal marks – current semester")
    st.dataframe(marks, hide_index=True, width="stretch",
                 column_config={"Internal (40)": st.column_config.ProgressColumn("Internal (40)", min_value=0, max_value=40, format="%d")})
    st.markdown("##### Semester results")
    if s["results"]:
        df = pd.DataFrame(s["results"]).rename(columns={"semester": "Semester", "sgpa": "SGPA", "backlogs": "Backlogs"})
        c1, c2 = st.columns([1.4, 1])
        with c1:
            line = alt.Chart(df).mark_line(point=alt.OverlayMarkDef(size=90, filled=True, color=ui.RED), color=ui.NAVY, strokeWidth=3).encode(
                x=alt.X("Semester:O"), y=alt.Y("SGPA:Q", scale=alt.Scale(domain=[4, 10])), tooltip=["Semester", "SGPA", "Backlogs"])
            st.altair_chart(line.properties(height=240), width="stretch")
        with c2:
            st.dataframe(df, hide_index=True, width="stretch")
            st.metric("CGPA", s["cgpa"])
    else:
        st.info("First-semester results are not declared yet.")


# ======================= STUDENT =======================
def student_dashboard(app, user):
    s = app.student(user["roll_no"])
    first = s["name"].split()[0]
    ui.topbar(f"Hello, {first} 👋", f"{s['program']} {s['branch']} · {s['year']} · Section {s['section']} · {TODAY.strftime('%A, %d %b %Y')}",
              [(s["roll_no"], ""), (s["regulation"], ""), (s["stay"], "green")])
    overall = app.overall_attendance(s)
    low = app.low_subjects(s)
    c = st.columns(4)
    ui.stat(c[0], "Overall attendance", f"{overall}%", f"{len(low)} subject(s) below 75%" if low else "All subjects safe", ui.bar_color(overall))
    ui.stat(c[1], "CGPA", s["cgpa"] or "—", f"{len(s['results'])} semesters" if s["results"] else "Results awaited", ui.NAVY)
    ui.stat(c[2], "Fee balance", rupees(s["fee"]["due"]), "Due " + fmt_date(s["fee"]["due_date"]) if s["fee"]["due"] else "Paid in full", ui.RED if s["fee"]["due"] else ui.GREEN)
    ui.stat(c[3], "Next exam", "Mid-II", "From 22 Dec 2026", ui.GOLD)
    st.write("")
    det = {k: v for k, v in low.items() if v < 65}
    cond = {k: v for k, v in low.items() if v >= 65}
    if det:
        ui.alert("⛔ <b>Detention risk:</b> " + ", ".join(f"<b>{esc(k)}</b> {v}%" for k, v in det.items()) +
                 " (below 65%). Meet your mentor and HOD this week.", "red")
    if cond:
        ui.alert("⚠️ <b>Condonation zone:</b> " + ", ".join(
            f"<b>{esc(k)}</b> {v}% (attend next {classes_needed(s['attendance'][k]['attended'], s['attendance'][k]['held'])})" for k, v in cond.items()) +
            ". Attend every class to cross 75%.", "amber")
    left, right = st.columns([1.35, 1])
    with left:
        ui.card("Attendance by subject", ui.bars([(k, v["percent"], f"{v['percent']}%  ({v['attended']}/{v['held']})") for k, v in s["attendance"].items()]))
        ui.card("Latest circulars", circulars_html(app, 4))
    with right:
        ui.card(f"Today's classes · {DAY}", today_classes(app, s["section"]))
        ev = ui.list_items([(fmt_date(e["date"]), f"<b>{esc(e['title'])}</b><br><span class='muted'>{esc(e['venue'])}</span>") for e in app.data["events"]])
        ui.card("Upcoming events", ev)
    st.markdown("##### Ask MRCET Assist")
    ask_buttons(["Can I write all my Mid-II exams?", "Explain Unit 3 of Data Mining simply", "Important DBMS questions"], "sd")


def student_attendance(app, user, s=None):
    s = s or app.student(user["roll_no"])
    ui.topbar("Attendance", f"{s['name']} · {s['section']} · rule: 75% needed, 65–74% condonation, below 65% detained")
    overall = app.overall_attendance(s)
    c = st.columns(3)
    ui.stat(c[0], "Overall", f"{overall}%", "75% needed", ui.bar_color(overall))
    ui.stat(c[1], "Classes attended", sum(v["attended"] for v in s["attendance"].values()), "this semester")
    ui.stat(c[2], "Classes held", sum(v["held"] for v in s["attendance"].values()), "this semester")
    st.write("")
    attendance_chart(s)
    rows = []
    for k, v in s["attendance"].items():
        need = classes_needed(v["attended"], v["held"])
        rows.append({"Subject": k, "Faculty": app.faculty[v["faculty"]]["name"], "Attended": v["attended"], "Held": v["held"], "Percent": v["percent"],
                     "Status": "✅ Safe" if v["percent"] >= 75 else ("⚠️ Condonation" if v["percent"] >= 65 else "⛔ Detained"),
                     "Classes needed for 75%": need})
    st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch",
                 column_config={"Percent": st.column_config.ProgressColumn("Percent", min_value=0, max_value=100, format="%d%%")})


def student_results(app, user, s=None):
    s = s or app.student(user["roll_no"])
    ui.topbar("Marks & Results", f"{s['name']} · {s['program']} {s['branch']} · Regulation {s['regulation']}")
    results_block(app, s)


def student_fees(app, user, s=None):
    s = s or app.student(user["roll_no"])
    ui.topbar("Fees", f"{s['name']} · Academic year {s['fee']['academic_year']}")
    fee_block(s)
    st.caption("Fee details only. Payments are made on the official MRCET fee portal.")


def student_timetable(app, user, section=None):
    section = section or app.student(user["roll_no"])["section"]
    info = app.sections[section]
    ui.topbar("Timetable", f"Section {section} · {info['program']} {info['branch']} · {info['year']} · {info['room']}", [("Today highlighted", "amber")])
    st.markdown(timetable_html(app, section), unsafe_allow_html=True)
    st.write("")
    subj = pd.DataFrame([{"Subject": x["name"], "Faculty": app.faculty[x["faculty"]]["name"], "Designation": app.faculty[x["faculty"]]["designation"]} for x in info["subjects"]])
    st.markdown("##### Subjects and faculty")
    st.dataframe(subj, hide_index=True, width="stretch")
    st.markdown("##### Mid-II examination schedule")
    st.dataframe(pd.DataFrame([{"Date": fmt_date(e["date"]), "Session": e["session"], "Subjects": e["subject"]} for e in app.data["exam_schedule"]]),
                 hide_index=True, width="stretch")


def notes_page(app, user, agent):
    ui.topbar("Notes & Question Papers", "Study material indexed for the AI assistant (RAG)")
    tabs = st.tabs(["📘 Notes", "📝 Previous papers"])
    for tab, folder in zip(tabs, ["data/notes", "data/question_papers"]):
        with tab:
            files = sorted(pathlib.Path(folder).glob("*.md"))
            for i, f in enumerate(files):
                title = f.read_text(encoding="utf-8").splitlines()[0].lstrip("# ").strip()
                with st.expander(title):
                    st.markdown(f.read_text(encoding="utf-8"))
                    st.button("✨ Explain this with AI", key=f"ex{folder}{i}", on_click=ask_ai,
                              args=(f"Explain the key points of '{title}' simply with an example",))
    st.caption("Faculty can add PDFs to data/notes or data/question_papers and rebuild the index from the AI Assistant page.")


def circulars_page(app, user):
    ui.topbar("Circulars, Exams & Events", "Latest notices from the college")
    a, b = st.columns([1.3, 1])
    with a:
        ui.card("Circulars", circulars_html(app))
    with b:
        ui.card("Mid-II exam schedule", ui.list_items([(fmt_date(e["date"]), f"{esc(e['subject'])}<br><span class='muted'>{esc(e['session'])}</span>") for e in app.data["exam_schedule"]]))
        ui.card("Events", ui.list_items([(fmt_date(e["date"]), f"<b>{esc(e['title'])}</b><br><span class='muted'>{esc(e['venue'])}</span>") for e in app.data["events"]]))


def campus_page(app, user, agent):
    ui.topbar("About MRCET", "Facts from the official website mrcet.com", [("NAAC A", "green"), ("NBA Tier-1", ""), ("Autonomous", "amber"), ("NIRF 251-300", "")])
    groups = [("🏛️ About", ["about-mrcet", "accreditations", "principal", "contacts"]),
              ("🎓 Admissions & fees", ["programmes", "admissions", "fee-structure", "scholarships"]),
              ("🏢 Departments", ["dept-cse", "dept-aiml", "dept-ece", "mtech"]),
              ("📚 Academics", ["attendance-rules", "exams", "academic-regulations", "academic-calendar"]),
              ("🏠 Facilities & careers", ["library", "hostel", "transport", "sports", "anti-ragging", "placements"])]
    tabs = st.tabs([g for g, _ in groups])
    for tab, (_, slugs) in zip(tabs, groups):
        with tab:
            cols = st.columns(2)
            for i, slug in enumerate(slugs):
                page = agent.okf.pages.get(slug)
                if not page:
                    continue
                body = esc(page.body).replace("\n", "<br>")
                import re as _re
                body = _re.sub(r"\[\[([^\]]+)\]\]", r"<span class='chip'>\1</span>", body)
                src = page.meta.get("source", "")
                link = f"<br><span class='muted'>Source: {esc(src)}</span>" if src else ""
                with cols[i % 2]:
                    ui.card(page.title, f"<div style='font-size:14px;line-height:1.6'>{body}</div>{link}")


# ======================= PARENT =======================
def parent_dashboard(app, user):
    s = app.student(user["roll_no"])
    ui.topbar("Welcome, Parent 🙏", f"Your ward: {s['name']} · {s['roll_no']} · {s['program']} {s['branch']} · {s['year']}")
    overall = app.overall_attendance(s)
    low = app.low_subjects(s)
    c = st.columns(4)
    ui.stat(c[0], "Attendance", f"{overall}%", f"{len(low)} subject(s) below 75%" if low else "Good standing", ui.bar_color(overall))
    ui.stat(c[1], "CGPA", s["cgpa"] or "—", "", ui.NAVY)
    ui.stat(c[2], "Fee balance", rupees(s["fee"]["due"]), "Due " + fmt_date(s["fee"]["due_date"]) if s["fee"]["due"] else "Paid", ui.RED if s["fee"]["due"] else ui.GREEN)
    mentor = app.faculty[s["mentor"]]
    ui.stat(c[3], "Mentor", mentor["name"].split(" ", 1)[-1], mentor["designation"], ui.GOLD)
    st.write("")
    if low:
        ui.alert("Attendance is low in " + ", ".join(f"<b>{esc(k)} ({v}%)</b>" for k, v in low.items()) +
                 f". Please talk to your ward and the mentor, {esc(mentor['name'])}.", "red" if min(low.values()) < 65 else "amber")
    a, b = st.columns([1.3, 1])
    with a:
        ui.card("Subject attendance", ui.bars([(k, v["percent"], f"{v['percent']}%") for k, v in s["attendance"].items()]))
    with b:
        ui.card("Circulars for parents", circulars_html(app, 4))
    st.markdown("##### Ask MRCET Assist")
    ask_buttons(["How is my child doing overall?", "Is any fee pending?", "How do I meet the HOD?"], "pd")


def parent_contact(app, user, agent):
    s = app.student(user["roll_no"])
    mentor = app.faculty[s["mentor"]]
    ui.topbar("Contacts", "Who to reach for what")
    ui.card("Your ward's mentor", f"<b>{esc(mentor['name'])}</b>, {esc(mentor['designation'])}, {esc(mentor['dept'])}<br><span class='muted'>{esc(mentor['email'])} (demo)</span>")
    page = agent.okf.pages.get("contacts")
    if page:
        ui.card("College contacts (mrcet.com)", esc(page.body).replace("\n", "<br>"))


# ======================= FACULTY =======================
def faculty_dashboard(app, user):
    f = app.faculty[user["faculty_id"]]
    ui.topbar(f"Good day, {f['name']}", f"{f['designation']} · {f['dept']} · {TODAY.strftime('%A, %d %b %Y')}",
              [(", ".join(f["subjects"][:3]), "")])
    studs = [s for sec in f["sections"] for s in app.in_section(sec)]
    my_low = [(s, sub, v["percent"]) for s in studs for sub, v in s["attendance"].items() if v["faculty"] == f["id"] and v["percent"] < 75]
    c = st.columns(4)
    ui.stat(c[0], "Sections", len(f["sections"]), ", ".join(f["sections"]))
    ui.stat(c[1], "Students", len(studs), "in demo data")
    ui.stat(c[2], "Below 75% in my subjects", len(my_low), "need follow-up", ui.RED if my_low else ui.GREEN)
    ui.stat(c[3], "Next", "Mid-II", "from 22 Dec", ui.GOLD)
    st.write("")
    a, b = st.columns([1.3, 1])
    with a:
        rows = [(s["roll_no"], f"<b>{esc(s['name'])}</b> · {esc(sub)} <span class='chip {'red' if p < 65 else 'amber'}'>{p}%</span>") for s, sub, p in my_low]
        ui.card("Attendance follow-ups (my subjects)", ui.list_items(rows) if rows else "<span class='muted'>No student is below 75% in your subjects.</span>")
    with b:
        sched = []
        for sec in f["sections"]:
            for p, sub in zip(app.data["periods"], app.sections[sec]["timetable"].get(DAY, [])):
                if sub in f["subjects"]:
                    sched.append((p, f"{esc(sub)} · {esc(sec)}"))
        ui.card(f"My classes today · {DAY}", ui.list_items(sorted(sched)) if sched else "<span class='muted'>No classes today.</span>")
    st.markdown("##### Ask MRCET Assist")
    ask_buttons(["Who is below 75% in my sections?", "Draft a parent email for low attendance", "Summarise my sections' performance"], "fd")


def faculty_classes(app, user):
    f = app.faculty[user["faculty_id"]]
    ui.topbar("My Classes", "Students in the sections you teach")
    for sec in f["sections"]:
        studs = app.in_section(sec)
        mine = [x["name"] for x in app.sections[sec]["subjects"] if x["faculty"] == f["id"]]
        st.markdown(f"#### {sec} · <span class='chip'>{esc(', '.join(mine))}</span>", unsafe_allow_html=True)
        rows = []
        for s in studs:
            r = {"Roll no.": s["roll_no"], "Name": s["name"]}
            for sub in mine:
                r[f"{sub} att %"] = s["attendance"][sub]["percent"]
                r[f"{sub} internal /40"] = s["marks"][sub]["internal_total"]
            r["Overall att %"] = app.overall_attendance(s)
            rows.append(r)
        st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")


def faculty_notice(app, user, agent):
    ui.topbar("Notice & Email Drafter", "AI drafts a notice or parent email in seconds")
    kind = st.segmented_control("Type", ["Class notice", "Parent email", "Circular"], default="Class notice")
    topic = st.text_area("What is it about?", "Mid-II exams from 22 Dec. Students below 75% attendance must meet me before 18 Dec for condonation.")
    if st.button("✨ Draft it", type="primary"):
        f = app.faculty[user["faculty_id"]]
        prompt = f"Write a short, polite {kind} for MRCET from {f['name']} ({f['designation']}, {f['dept']}). Topic: {topic}. Use a clear subject line and bullet points where useful."
        if agent.llm.available:
            with st.spinner("Drafting..."):
                try:
                    text = agent.llm.generate("You write clear, professional college communications for MRCET, Hyderabad.", prompt, temperature=0.4)
                except Exception as exc:
                    text = f"AI not available right now: {exc}"
        else:
            text = f"**Subject:** {kind} – Mid-II exams\n\nDear students,\n\n{topic}\n\nRegards,\n{f['name']}"
        st.session_state.draft = text
    if st.session_state.get("draft"):
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown(st.session_state.draft)
        st.markdown("</div>", unsafe_allow_html=True)
        st.code(st.session_state.draft, language=None)
        st.caption("Copy from the box above (copy icon at top right).")


def faculty_timetable(app, user):
    f = app.faculty[user["faculty_id"]]
    sec = st.selectbox("Section", f["sections"])
    student_timetable(app, user, sec)


# ======================= HOD =======================
def dept_students(app, dept):
    return app.in_dept(dept)


def hod_dashboard(app, user):
    dept = user["dept"]
    studs = dept_students(app, dept)
    ui.topbar(f"Department of {dept}", f"Head of Department dashboard · {TODAY.strftime('%d %b %Y')}", [("Demo data", "amber")])
    risk = app.at_risk(studs)
    det = [s for s in studs if any(v < 65 for v in app.low_subjects(s).values())]
    c = st.columns(4)
    ui.stat(c[0], "Students", len(studs), "in demo data")
    ui.stat(c[1], "Avg attendance", f"{round(sum(app.overall_attendance(s) for s in studs) / max(1, len(studs)))}%", "department", ui.GREEN)
    ui.stat(c[2], "At risk", len(risk), f"{len(det)} may be detained", ui.RED)
    ui.stat(c[3], "Fee outstanding", rupees(sum(s["fee"]["due"] for s in studs)), "department", ui.AMBER)
    st.write("")
    a, b = st.columns([1.2, 1])
    with a:
        df = pd.DataFrame([{"Student": s["name"].split()[0], "Attendance %": app.overall_attendance(s)} for s in studs])
        ch = alt.Chart(df).mark_bar(cornerRadiusEnd=6).encode(x=alt.X("Student:N", sort="-y", title=None), y=alt.Y("Attendance %:Q", scale=alt.Scale(domain=[0, 100])),
                                                              color=alt.condition(alt.datum["Attendance %"] >= 75, alt.value(ui.GREEN), alt.value(ui.AMBER)),
                                                              tooltip=["Student", "Attendance %"])
        rule = alt.Chart(pd.DataFrame({"y": [75]})).mark_rule(strokeDash=[6, 4]).encode(y="y:Q")
        st.markdown("##### Overall attendance by student")
        st.altair_chart((ch + rule).properties(height=300), width="stretch")
    with b:
        rows = []
        for s in risk:
            reasons = [f"{k} {v}%" for k, v in app.low_subjects(s).items()]
            if s["fee"]["due"] > 50000:
                reasons.append("fee due " + rupees(s["fee"]["due"]))
            if s["cgpa"] and s["cgpa"] < 6.5:
                reasons.append(f"CGPA {s['cgpa']}")
            rows.append((s["roll_no"], f"<b>{esc(s['name'])}</b><br><span class='muted'>{esc('; '.join(reasons))}</span>"))
        ui.card("Students needing attention", ui.list_items(rows) or "<span class='muted'>None</span>")
    st.markdown("##### Ask MRCET Assist")
    ask_buttons(["Give me a department risk report", "Who may be detained and what should we do?", "Fee defaulters list"], "hd")


def hod_students(app, user):
    studs = dept_students(app, user["dept"])
    ui.topbar("Students", f"All {user['dept']} students in the demo data")
    rows = [{"Roll no.": s["roll_no"], "Name": s["name"], "Section": s["section"], "Attendance %": app.overall_attendance(s),
             "Lowest subject": min(s["attendance"].items(), key=lambda kv: kv[1]["percent"])[0], "CGPA": s["cgpa"], "Fee due": s["fee"]["due"]} for s in studs]
    st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch",
                 column_config={"Attendance %": st.column_config.ProgressColumn("Attendance %", min_value=0, max_value=100, format="%d%%"),
                                "Fee due": st.column_config.NumberColumn("Fee due (₹)", format="%d")})
    pick = st.selectbox("Open a student profile", [f"{s['roll_no']} · {s['name']}" for s in studs])
    s = app.student(pick.split(" · ")[0])
    t1, t2, t3 = st.tabs(["Attendance", "Marks & results", "Fees"])
    with t1:
        attendance_chart(s)
    with t2:
        results_block(app, s)
    with t3:
        fee_block(s)


def hod_faculty(app, user):
    ui.topbar("Faculty", f"Faculty teaching {user['dept']} sections (demo)")
    secs = [k for k, v in app.sections.items() if v["branch"] == user["dept"]]
    rows = []
    for f in app.faculty.values():
        mine = [x for x in f["sections"] if x in secs]
        if mine:
            rows.append({"Name": f["name"], "Designation": f["designation"], "Subjects": ", ".join(f["subjects"]), "Sections": ", ".join(mine)})
    st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")


# ======================= PRINCIPAL =======================
def principal_dashboard(app, user):
    studs = list(app.students.values())
    ui.topbar("Institution Overview", f"Principal's dashboard · {TODAY.strftime('%A, %d %b %Y')}", [("NAAC A", "green"), ("NBA Tier-1", ""), ("Demo data", "amber")])
    paid = sum(s["fee"]["paid"] for s in studs)
    due = sum(s["fee"]["due"] for s in studs)
    risk = app.at_risk(studs)
    c = st.columns(4)
    ui.stat(c[0], "Students (demo)", len(studs), f"{len(app.faculty)} faculty")
    ui.stat(c[1], "Avg attendance", f"{round(sum(app.overall_attendance(s) for s in studs) / len(studs))}%", "institution", ui.GREEN)
    ui.stat(c[2], "Fee collected", rupees(paid), f"{round(100 * paid / (paid + due))}% of demand", ui.NAVY)
    ui.stat(c[3], "Students at risk", len(risk), "attendance / fees / CGPA", ui.RED)
    st.write("")
    a, b = st.columns(2)
    with a:
        by = {}
        for s in studs:
            by.setdefault(s["branch"], []).append(app.overall_attendance(s))
        df = pd.DataFrame([{"Department": d, "Avg attendance %": round(sum(v) / len(v))} for d, v in by.items()])
        st.markdown("##### Attendance by department")
        st.altair_chart(alt.Chart(df).mark_bar(cornerRadiusEnd=6, color=ui.NAVY).encode(
            x=alt.X("Avg attendance %:Q", scale=alt.Scale(domain=[0, 100])), y=alt.Y("Department:N", sort="-x", title=None),
            tooltip=list(df.columns)).properties(height=220), width="stretch")
    with b:
        p = app.data["placements_summary"]
        dfp = pd.DataFrame([{"Department": d, "Placed %": round(100 * v["placed"] / v["eligible"])} for d, v in p["by_dept"].items()])
        st.markdown(f"##### Placements, batch {p['batch']} (sample)")
        st.altair_chart(alt.Chart(dfp).mark_bar(cornerRadiusEnd=6, color=ui.RED).encode(
            x=alt.X("Placed %:Q", scale=alt.Scale(domain=[0, 100])), y=alt.Y("Department:N", sort="-x", title=None),
            tooltip=list(dfp.columns)).properties(height=220), width="stretch")
    a, b = st.columns(2)
    with a:
        g = app.data["complaints"]
        ui.card("Grievances", ui.list_items([(x["id"], f"<span class='chip {'green' if x['status']=='Resolved' else 'amber'}'>{esc(x['status'])}</span> <b>{esc(x['type'])}</b>: {esc(x['text'])}") for x in g]))
    with b:
        ui.card("Latest circulars", circulars_html(app, 4))
    st.markdown("##### Ask MRCET Assist")
    ask_buttons(["Give me an executive summary for today", "Which department needs attention and why?", "Draft a message to all HODs about Mid-II"], "pr")


def principal_departments(app, user):
    ui.topbar("Departments", "Department-wise comparison (demo data)")
    rows = []
    by = {}
    for s in app.students.values():
        by.setdefault(s["branch"], []).append(s)
    for d, studs in by.items():
        cg = [s["cgpa"] for s in studs if s["cgpa"]]
        rows.append({"Department": d, "Students": len(studs), "Avg attendance %": round(sum(app.overall_attendance(s) for s in studs) / len(studs)),
                     "Avg CGPA": round(sum(cg) / len(cg), 2) if cg else None, "At risk": len(app.at_risk(studs)),
                     "Fee due (₹)": sum(s["fee"]["due"] for s in studs)})
    st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch",
                 column_config={"Avg attendance %": st.column_config.ProgressColumn("Avg attendance %", min_value=0, max_value=100, format="%d%%")})
    st.markdown("##### All students")
    hod_students(app, {"dept": ""})


def principal_placements(app, user, agent):
    p = app.data["placements_summary"]
    ui.topbar("Training & Placements", f"Batch {p['batch']} · sample figures, recruiters and TPO from mrcet.com")
    rows = [{"Department": d, "Eligible": v["eligible"], "Placed": v["placed"], "Placed %": round(100 * v["placed"] / v["eligible"])} for d, v in p["by_dept"].items()]
    c = st.columns(3)
    tot_e, tot_p = sum(r["Eligible"] for r in rows), sum(r["Placed"] for r in rows)
    ui.stat(c[0], "Eligible", tot_e, "sample")
    ui.stat(c[1], "Placed", tot_p, "sample", ui.GREEN)
    ui.stat(c[2], "Placement rate", f"{round(100 * tot_p / tot_e)}%", "sample", ui.RED)
    st.write("")
    st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch",
                 column_config={"Placed %": st.column_config.ProgressColumn("Placed %", min_value=0, max_value=100, format="%d%%")})
    st.markdown("".join(f"<span class='chip'>{esc(r)}</span>" for r in p["top_recruiters"]), unsafe_allow_html=True)
    page = agent.okf.pages.get("placements")
    if page:
        ui.card("From mrcet.com", esc(page.body).replace("\n", "<br>"))


def finance_page(app, user):
    studs = list(app.students.values())
    ui.topbar("Fees & Finance", "Collection status for 2026-27 (demo data)")
    paid, due = sum(s["fee"]["paid"] for s in studs), sum(s["fee"]["due"] for s in studs)
    c = st.columns(3)
    ui.stat(c[0], "Demand", rupees(paid + due), "")
    ui.stat(c[1], "Collected", rupees(paid), f"{round(100 * paid / (paid + due))}%", ui.GREEN)
    ui.stat(c[2], "Outstanding", rupees(due), f"{sum(1 for s in studs if s['fee']['due'])} students", ui.RED)
    st.write("")
    df = pd.DataFrame([{"Roll no.": s["roll_no"], "Name": s["name"], "Section": s["section"], "Total": s["fee"]["total"], "Paid": s["fee"]["paid"],
                        "Due": s["fee"]["due"], "Scholarship": s["fee"]["scholarship"] or ""} for s in studs]).sort_values("Due", ascending=False)
    st.dataframe(df, hide_index=True, width="stretch",
                 column_config={c: st.column_config.NumberColumn(c + " (₹)", format="%d") for c in ["Total", "Paid", "Due"]})


def grievances_page(app, user):
    ui.topbar("Grievances", "Complaints raised through the portal (demo)")
    g = app.data["complaints"]
    st.dataframe(pd.DataFrame(g).rename(columns={"id": "ID", "date": "Date", "type": "Type", "text": "Complaint", "status": "Status"}),
                 hide_index=True, width="stretch")


# ======================= ADMIN =======================
def admin_circulars(app, user):
    ui.topbar("Circulars", "Publish a notice to the portal")
    with st.form("newcirc", clear_on_submit=True):
        t = st.text_input("Title")
        cat = st.selectbox("Category", ["Academics", "Exams", "Fees", "Events", "Holidays", "Placements"])
        aud = st.selectbox("Audience", ["all", "students", "parents", "faculty"])
        if st.form_submit_button("Publish") and t.strip():
            n = len(app.data["circulars"]) + 1
            app.data["circulars"].insert(0, {"no": f"MRCET/ADMIN/2026/{200 + n}", "date": TODAY.isoformat(), "title": t.strip(), "for": aud, "category": cat})
            st.success("Published. Everyone sees it now. (Kept until the app restarts in this demo.)")
    ui.card("All circulars", circulars_html(app))


def admin_users(app, user):
    ui.topbar("User accounts", "Demo logins (passwords are stored as SHA-256 hashes)")
    rows = [{"Username": u["username"], "Role": u["role"], "Name": u["name"]} for u in app.data["users"]]
    st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")
