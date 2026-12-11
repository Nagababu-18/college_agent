"""Smart College Assistant - Streamlit chat app.

Run locally:   streamlit run app.py
"""
import os
import pathlib

import streamlit as st

BASE = pathlib.Path(__file__).parent.resolve()

st.set_page_config(page_title="Smart College Assistant", page_icon="🎓", layout="wide")


def secret(name, default=""):
    try:
        return st.secrets.get(name, os.getenv(name, default))
    except Exception:
        return os.getenv(name, default)


for key in ("GEMINI_API_KEY", "GEMINI_MODEL", "GEMINI_EMBED_MODEL", "COLLEGE_NAME"):
    value = secret(key)
    if value:
        os.environ[key] = value

from agent import CollegeAgent  # noqa: E402  (after env is set)


@st.cache_resource(show_spinner="Loading the college knowledge...")
def load_agent():
    agent = CollegeAgent(base=str(BASE))
    if not agent.rag.chunks:  # first run: build the RAG index from data/
        agent.rag.build()
    return agent


agent = load_agent()

# ---------------- sidebar: demo login ----------------
with st.sidebar:
    st.title("🎓 Smart College Assistant")
    st.caption(agent.college)
    role = st.selectbox("I am a", ["student", "faculty", "admin", "parent"],
                        format_func=lambda r: {"admin": "Admin / HOD"}.get(r, r.title()))
    user = {"role": role}
    students = agent.app.students
    if role in ("student", "parent"):
        roll = st.selectbox("Roll number" if role == "student" else "Child's roll number", list(students))
        user.update(roll_no=roll, name=students[roll]["name"] if role == "student" else f"Parent of {students[roll]['name']}")
    elif role == "faculty":
        user.update(section=st.selectbox("My section", agent.app.sections()), name="Faculty")
    else:
        user.update(name="HOD")
    st.divider()
    mode = "Gemini: " + agent.llm.model if agent.llm.available else "Offline demo (no API key)"
    st.caption(f"Mode: {mode}")
    st.caption(f"OKF pages: {len(agent.okf.pages)} · RAG chunks: {len(agent.rag.chunks)}")
    if st.button("Rebuild notes index"):
        with st.spinner("Indexing notes and question papers..."):
            n = agent.rag.build()
        st.success(f"Indexed {n} chunks")
    st.caption("Demo login only. Connect college login (SSO) before real use.")

# reset chat when the user changes
user_key = f"{user['role']}:{user.get('roll_no') or user.get('section') or ''}"
if st.session_state.get("user_key") != user_key:
    st.session_state.user_key = user_key
    st.session_state.messages = []

st.header(f"Hello, {user.get('name', 'there')} 👋")
st.write("Ask about notes, past papers, rules, attendance, fees or results.")

EXAMPLES = {
    "student": ["Give me Unit 3 notes of Data Mining", "Can I write the DBMS exam?", "Important questions for Compiler Design"],
    "faculty": ["Who is below 75% in my section?", "Draft a notice about condonation", "Explain 3NF with an example"],
    "admin": ["Give me an attendance summary of all sections", "What is the condonation rule?", "List the latest circulars"],
    "parent": ["What is my child's attendance?", "Is any fee due?", "Who do I contact about fees?"],
}
cols = st.columns(3)
clicked = None
for col, example in zip(cols, EXAMPLES[role]):
    if col.button(example, use_container_width=True):
        clicked = example

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

question = st.chat_input("Ask anything about college...") or clicked
if question:
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            result = agent.answer(question, user, history=st.session_state.messages[:-1])
        st.markdown(result["answer"])
        plan = result["plan"]
        used = [name for name in ("okf", "rag", "college_app") if plan.get(name)]
        with st.expander("How I answered: " + (" + ".join(u.upper().replace("_", " ") for u in used) or "no source")):
            st.write(f"Router ({plan.get('mode')}): {plan.get('reason', '')}")
            for s in result["sources"]:
                st.write("• " + s)
    st.session_state.messages.append({"role": "assistant", "content": result["answer"]})
