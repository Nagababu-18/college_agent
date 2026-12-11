"""MRCET Smart Campus Portal with an AI assistant (hybrid OKF + RAG + college records).

Run locally:  streamlit run app.py
"""
import os
import pathlib

import streamlit as st

BASE = pathlib.Path(__file__).parent.resolve()
st.set_page_config(page_title="MRCET Smart Campus", page_icon="🎓", layout="wide", initial_sidebar_state="expanded")


def secret(name, default=""):
    try:
        return st.secrets.get(name, os.getenv(name, default))
    except Exception:
        return os.getenv(name, default)


for key in ("GEMINI_API_KEY", "GEMINI_MODEL", "GEMINI_EMBED_MODEL", "COLLEGE_NAME"):
    if secret(key):
        os.environ[key] = secret(key)

from agent import CollegeAgent  # noqa: E402
from views import pages as P  # noqa: E402
from views import ui  # noqa: E402
from views.ui import esc  # noqa: E402

ui.inject()


@st.cache_resource(show_spinner="Starting MRCET Assist…")
def load_agent():
    agent = CollegeAgent(base=str(BASE))
    if not agent.rag.chunks:
        agent.rag.build()
    return agent


agent = load_agent()
app = agent.app

ROLE_LABEL = {"student": "Student", "parent": "Parent", "faculty": "Faculty", "hod": "Head of Department",
              "principal": "Principal", "admin": "Administration"}

MENUS = {
    "student": {"Dashboard": "🏠", "Attendance": "🗓️", "Marks & Results": "📊", "Fees": "💳", "Timetable": "⏰",
                "Notes & Papers": "📘", "Circulars & Events": "📢", "About MRCET": "🏛️", "AI Assistant": "✨"},
    "parent": {"Dashboard": "🏠", "Attendance": "🗓️", "Marks & Results": "📊", "Fees": "💳", "Circulars & Events": "📢",
               "Contacts": "📞", "About MRCET": "🏛️", "AI Assistant": "✨"},
    "faculty": {"Dashboard": "🏠", "My Classes": "👩‍🎓", "Timetable": "⏰", "Notice Drafter": "✍️", "Notes & Papers": "📘",
                "Circulars & Events": "📢", "About MRCET": "🏛️", "AI Assistant": "✨"},
    "hod": {"Dashboard": "🏠", "Students": "👩‍🎓", "Faculty": "🧑‍🏫", "Fees & Finance": "💰", "Circulars & Events": "📢",
            "About MRCET": "🏛️", "AI Assistant": "✨"},
    "principal": {"Dashboard": "🏠", "Departments": "🏢", "Placements": "💼", "Fees & Finance": "💰", "Grievances": "📮",
                  "Circulars & Events": "📢", "About MRCET": "🏛️", "AI Assistant": "✨"},
    "admin": {"Dashboard": "🏠", "Circulars": "📢", "Fees & Finance": "💰", "Grievances": "📮", "User Accounts": "🔐",
              "About MRCET": "🏛️", "AI Assistant": "✨"},
}

SUGGEST = {
    "student": ["Can I write all my Mid-II exams?", "What is my fee balance and due date?", "Explain normalization with an example",
                "Important questions for Compiler Design", "What is my timetable tomorrow?", "Who is the CSE HOD?"],
    "parent": ["How is my child doing overall?", "Is any fee pending?", "Which subjects need attention?",
               "When are the Mid-II exams?", "What hostel facilities are there?", "How do I contact the principal's office?"],
    "faculty": ["Who is below 75% in my sections?", "Draft a parent email for low attendance", "Summarise my sections' internal marks",
                "What is the condonation rule?", "Explain CRC with an example for my class", "When does CRT Phase II start?"],
    "hod": ["Give me a department risk report", "Who may be detained?", "Fee defaulters in my department",
            "Compare sections by attendance", "What is the attendance rule?", "Draft a notice to parents of at-risk students"],
    "principal": ["Executive summary for today", "Which department needs attention?", "Fee collection status",
                  "Open grievances and suggested actions", "Our accreditations and rankings", "Draft a message to all HODs"],
    "admin": ["Fee outstanding by student", "Open grievances", "Draft a circular for Sankranti holidays",
              "Latest circulars", "Office contact details", "Scholarship eligibility"],
}


# ============================== LOGIN ==============================
DEMO = [("Student", "MR23CSE002", "student@123"), ("Parent", "PMR23CSE003", "parent@123"), ("Faculty", "F01", "faculty@123"),
        ("HOD (CSE)", "hod.cse", "hod@123"), ("Principal", "principal", "principal@123"), ("Admin", "admin", "admin@123")]


def fill(u, p):
    st.session_state.login_user, st.session_state.login_pass = u, p


def login_screen():
    st.markdown("<style>[data-testid='stSidebar'],[data-testid='stSidebarCollapsedControl']{display:none}</style>", unsafe_allow_html=True)
    left, right = st.columns([1.25, 1], gap="large")
    with left:
        st.markdown("""
<div class="hero"><div class="ring"></div>
 <div class="brand"><div class="logo">MR</div><div><div class="t1" style="color:#fff">MRCET Smart Campus</div>
 <div class="t2" style="color:#C9D3E6">Malla Reddy College of Engineering &amp; Technology · Autonomous</div></div></div>
 <div class="badges"><span>NAAC A</span><span>NBA Tier-1</span><span>UGC Autonomous</span><span>NIRF 251-300</span></div>
 <h1>Your college,<br>one smart assistant.</h1>
 <p>Attendance, results, fees, timetable, notes and every MRCET rule, answered instantly by MRCET Assist.</p>
 <div class="f"><div class="dot" style="background:#F2A900">1</div><div><b>Hybrid AI agent</b> – OKF handbook for exact rules, RAG over notes and past papers, live college records.</div></div>
 <div class="f"><div class="dot" style="background:#8EDDEE">2</div><div><b>Role-aware</b> – students, parents, faculty, HODs, principal and admin each see only their data.</div></div>
 <div class="f"><div class="dot" style="background:#CDEED7">3</div><div><b>Always cites sources</b> – every answer shows where it came from.</div></div>
</div>""", unsafe_allow_html=True)
    with right:
        st.markdown('<div class="login-card"><h2>Sign in</h2><div class="muted">Use your roll number, parent ID or staff ID.</div></div>', unsafe_allow_html=True)
        with st.form("login"):
            u = st.text_input("User ID", key="login_user", placeholder="e.g. MR23CSE002")
            p = st.text_input("Password", type="password", key="login_pass")
            ok = st.form_submit_button("Sign in →", width="stretch", type="primary")
        if ok:
            user = app.login(u, p)
            if user:
                st.session_state.user = user
                st.session_state.nav = "Dashboard"
                st.rerun()
            else:
                st.error("Wrong user ID or password.")
        st.markdown("**Demo accounts** – tap to fill")
        cols = st.columns(3)
        for i, (label, uid, pw) in enumerate(DEMO):
            cols[i % 3].button(label, key=f"demo{i}", on_click=fill, args=(uid, pw), width="stretch")
        with st.expander("All demo logins"):
            st.markdown("- **Students:** MR23CSE001–004, MR23CSE061, MR23AIM014, MR23AIM027, MR23ECE033, MR25MTC005, MR25MTC011 · password `student@123`\n"
                        "- **Parents:** P + roll no. (e.g. PMR23CSE001) · `parent@123`\n"
                        "- **Faculty:** F01–F07 · `faculty@123`\n- **HOD:** hod.cse, hod.ece · `hod@123`\n"
                        "- **Principal:** principal · `principal@123` · **Admin:** admin · `admin@123`")
        st.markdown('<div class="demo-note">Prototype for an M.Tech CSE seminar. Students, marks and fees are demo data; '
                    'college facts come from the public website mrcet.com.</div>', unsafe_allow_html=True)


# ============================== ASSISTANT ==============================
def assistant_page(user):
    ui.topbar("MRCET Assist ✨", "Ask anything about your studies, records or the college. Answers cite their sources.",
              [("Gemini · " + agent.llm.model, "green") if agent.llm.available else ("Offline demo mode", "amber")])
    key = "chat_" + user["username"]
    msgs = st.session_state.setdefault(key, [])
    if not msgs:
        st.markdown("**Try asking:**")
        cols = st.columns(3)
        for i, q in enumerate(SUGGEST[user["role"]]):
            cols[i % 3].button(q, key=f"sg{i}", on_click=P.ask_ai, args=(q,), width="stretch")
    for m in msgs:
        with st.chat_message(m["role"], avatar="🧑" if m["role"] == "user" else "🎓"):
            st.markdown(m["content"])
            if m.get("meta"):
                with st.expander(m["meta"]["title"]):
                    for line in m["meta"]["lines"]:
                        st.caption(line)
    q = st.chat_input("Ask MRCET Assist…") or st.session_state.pop("pending_q", None)
    if q:
        msgs.append({"role": "user", "content": q})
        with st.chat_message("user", avatar="🧑"):
            st.markdown(q)
        with st.chat_message("assistant", avatar="🎓"):
            with st.spinner("Checking the handbook, notes and your records…"):
                r = agent.answer(q, user, history=msgs[:-1])
            st.markdown(r["answer"])
            used = [n.upper().replace("_", " ") for n in ("okf", "rag", "college_app") if r["plan"].get(n)]
            meta = {"title": "How I answered: " + (" + ".join(used) or "—"),
                    "lines": [f"Router ({r['plan'].get('mode')}): {r['plan'].get('reason', '')}"] + r["sources"]}
            with st.expander(meta["title"]):
                for line in meta["lines"]:
                    st.caption(line)
        msgs.append({"role": "assistant", "content": r["answer"], "meta": meta})
    if msgs:
        c1, c2 = st.columns([1, 5])
        if c1.button("Clear chat"):
            st.session_state[key] = []
            st.rerun()
    if user["role"] in ("faculty", "hod", "principal", "admin"):
        with st.expander("Knowledge base"):
            st.caption(f"OKF handbook pages: {len(agent.okf.pages)} · RAG chunks: {len(agent.rag.chunks)}")
            if st.button("Rebuild notes index"):
                with st.spinner("Indexing…"):
                    n = agent.rag.build()
                st.success(f"Indexed {n} chunks")


# ============================== ROUTER ==============================
def sidebar(user):
    menu = MENUS[user["role"]]
    with st.sidebar:
        st.markdown('<div class="brand"><div class="logo">MR</div><div><div class="t1">MRCET</div><div class="t2">Smart Campus Portal</div></div></div>', unsafe_allow_html=True)
        sub = user.get("roll_no") if user["role"] in ("student", "parent") else ROLE_LABEL[user["role"]]
        if user["role"] == "parent":
            sub = "Parent of " + app.student(user["roll_no"])["name"]
        st.markdown(f'<div class="who"><div class="avatar">{ui.initials(user["name"])}</div><div><div class="n">{esc(user["name"])}</div>'
                    f'<div class="r">{esc(sub)}</div></div></div>', unsafe_allow_html=True)
        if st.session_state.get("nav") not in menu:
            st.session_state.nav = "Dashboard"
        st.radio("Menu", list(menu), key="nav", format_func=lambda k: f"{menu[k]}  {k}", label_visibility="collapsed")
        st.write("")
        if st.button("Sign out"):
            for k in list(st.session_state):
                del st.session_state[k]
            st.rerun()
        st.caption("Demo data · facts from mrcet.com")


def main():
    user = st.session_state.get("user")
    if not user:
        login_screen()
        return
    sidebar(user)
    page, role = st.session_state.nav, user["role"]
    if page == "AI Assistant":
        return assistant_page(user)
    if page == "About MRCET":
        return P.campus_page(app, user, agent)
    if page == "Circulars & Events":
        return P.circulars_page(app, user)
    child = app.student(user["roll_no"]) if role == "parent" else None
    routes = {
        "student": {"Dashboard": lambda: P.student_dashboard(app, user), "Attendance": lambda: P.student_attendance(app, user),
                    "Marks & Results": lambda: P.student_results(app, user), "Fees": lambda: P.student_fees(app, user),
                    "Timetable": lambda: P.student_timetable(app, user), "Notes & Papers": lambda: P.notes_page(app, user, agent)},
        "parent": {"Dashboard": lambda: P.parent_dashboard(app, user), "Attendance": lambda: P.student_attendance(app, user, child),
                   "Marks & Results": lambda: P.student_results(app, user, child), "Fees": lambda: P.student_fees(app, user, child),
                   "Contacts": lambda: P.parent_contact(app, user, agent)},
        "faculty": {"Dashboard": lambda: P.faculty_dashboard(app, user), "My Classes": lambda: P.faculty_classes(app, user),
                    "Timetable": lambda: P.faculty_timetable(app, user), "Notice Drafter": lambda: P.faculty_notice(app, user, agent),
                    "Notes & Papers": lambda: P.notes_page(app, user, agent)},
        "hod": {"Dashboard": lambda: P.hod_dashboard(app, user), "Students": lambda: P.hod_students(app, user),
                "Faculty": lambda: P.hod_faculty(app, user), "Fees & Finance": lambda: P.finance_page(app, user)},
        "principal": {"Dashboard": lambda: P.principal_dashboard(app, user), "Departments": lambda: P.principal_departments(app, user),
                      "Placements": lambda: P.principal_placements(app, user, agent), "Fees & Finance": lambda: P.finance_page(app, user),
                      "Grievances": lambda: P.grievances_page(app, user)},
        "admin": {"Dashboard": lambda: P.principal_dashboard(app, user), "Circulars": lambda: P.admin_circulars(app, user),
                  "Fees & Finance": lambda: P.finance_page(app, user), "Grievances": lambda: P.grievances_page(app, user),
                  "User Accounts": lambda: P.admin_users(app, user)},
    }
    routes[role].get(page, routes[role]["Dashboard"])()


main()
