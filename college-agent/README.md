# Smart College Assistant (hybrid OKF + RAG agent)

A sample AI agent for Malla Reddy College of Engineering & Technology (MRCET).
Students, faculty, admins and parents ask questions in one chat. The agent works like this:

1. A **router** decides where to look.
2. The **OKF handbook** (`okf/`) holds the rules, fees policy, departments and people.
3. **RAG** (`data/notes`, `data/question_papers`) searches the notes, syllabus and past papers.
4. The **college app connector** (`agent/college_app.py`) gets the user's own attendance, fee due, results and circulars.
5. **Gemini** writes the answer in the style set by that role's prompt, with sources.

All data in this repo is **sample data**. Replace it before real use.

## 1. Run it on your laptop (10 minutes)

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate     Mac/Linux: source .venv/bin/activate
pip install -r requirements.txt
cp .streamlit/secrets.toml.example .streamlit/secrets.toml   # then paste your key inside
streamlit run app.py
```

- Get a free Gemini API key at https://aistudio.google.com (Get API key).
- **No key?** The app still runs in *offline demo mode*. It uses keyword search and shows the matching text without an LLM.
- Open http://localhost:8501. In the sidebar, pick a role and a demo roll number, then try the example buttons.

## 2. Deploy free on Streamlit Community Cloud

1. Push this folder to a **GitHub** repo. `secrets.toml` is in `.gitignore`, so your key is never pushed.
2. Go to https://share.streamlit.io, choose **New app**, pick the repo and set the main file to `app.py`.
3. Open **Advanced settings > Secrets** and paste the four lines from `.streamlit/secrets.toml.example` with your key filled in.
4. Click **Deploy**. You get a public link like `https://your-app.streamlit.app`.

**Other options:**
- **Docker** (any server, Render, Railway, Google Cloud Run):
  `docker build -t college-agent . && docker run -p 8501:8501 -e GEMINI_API_KEY=... college-agent`
- **College server:** the same Docker command. To keep all data inside the college, swap Gemini for a local model in `agent/llm.py`.

## 3. Add your college's real content

| What | Where | Then |
|---|---|---|
| Notes, syllabus, lab manuals (PDF/MD/TXT) | `data/notes/` | Sidebar: **Rebuild notes index** (or `python build_index.py`) |
| Previous question papers | `data/question_papers/` | Rebuild the index |
| Rules, fees, contacts, departments | `okf/` Markdown pages | Restart the app |
| Live attendance, fees, results | `agent/college_app.py` | Replace the JSON reads with the college app's API calls |

### OKF page format
Each page is one topic with an info card on top:

```markdown
---
title: Attendance rule
about: Minimum attendance needed to write semester exams
owner: Exam cell
for: [student, faculty, admin, parent]   # who may read this page ("all" = everyone)
tags: [attendance, eligibility]
---
Minimum attendance: 75% in each subject.
See also: [[condonation]] [[exams]]
```

`[[links]]` connect pages. The agent reads the chosen page plus the pages it links to.

## 4. Project layout

```
app.py                  Streamlit chat UI (demo login, examples, sources)
build_index.py          Builds the RAG index from data/
agent/agent.py          Router + gather + answer (the agent)
agent/okf.py            OKF handbook loader, access by role, link following
agent/rag.py            Chunking, Gemini embeddings, cosine search (keyword fallback)
agent/college_app.py    Connector to the existing college app (sample JSON now)
agent/prompts.py        Role prompts and router prompt
agent/llm.py            Gemini wrapper (model names set via secrets)
okf/                    The college handbook (sample)
data/                   Notes, question papers, college app sample data
```

## 5. Before real students use it

- **Login:** the sidebar login is for the demo only. Anyone can pick any roll number. Connect the college's real login (SSO or the college app's login) and take `role` and `roll_no` from it.
- **Privacy:** student records are filtered by role in `college_app.py` (`records_for`). Review this with the college.
- **Approval:** get the college's permission before connecting to the real college app, and use its official API.
- **Accuracy:** the agent is told to answer only from college data and to cite sources. Check its answers before announcing it.
- **Models:** model names change over time. If a model is retired, update `GEMINI_MODEL` in secrets.
