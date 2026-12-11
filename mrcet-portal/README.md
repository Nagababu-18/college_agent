# MRCET Smart Campus Portal + MRCET Assist (AI agent)

A complete college portal prototype for Malla Reddy College of Engineering & Technology (MRCET), Hyderabad.
Every role logs in and gets its own dashboard. **MRCET Assist**, the AI agent, answers questions using three sources:
- **OKF handbook** (`okf/`): 23 pages of MRCET facts taken from the public website mrcet.com, such as the principal, HODs, programmes, intake, admissions, fees, scholarships, exam branch, library, hostel, transport, placements and contacts.
- **RAG** (`data/notes`, `data/question_papers`): notes and past papers, searched with Gemini embeddings.
- **College records** (`data/college.json`): attendance, marks, results, fees, timetables, circulars and grievances.

Students, marks, fees and staff accounts are **DEMO data**. College facts come from mrcet.com.

## Demo logins

| Role | User ID | Password |
|---|---|---|
| Student | MR23CSE001 … MR23CSE004, MR23CSE061, MR23AIM014, MR23AIM027, MR23ECE033, MR25MTC005, MR25MTC011 | student@123 |
| Parent | P + roll no. (e.g. PMR23CSE003) | parent@123 |
| Faculty | F01 … F07 | faculty@123 |
| HOD | hod.cse, hod.ece | hod@123 |
| Principal | principal | principal@123 |
| Admin | admin | admin@123 |

The login screen also has one-tap demo buttons.

**Good demo students:**
- `MR23CSE002` (Kiran): low attendance and fee due.
- `MR23CSE003` (Sai Teja): detention risk.
- `MR23AIM014` (Sneha): topper.

## What each role gets
- **Student:** dashboard (attendance, CGPA, fee balance, alerts, today's classes, events), subject attendance with "classes needed to reach 75%", internal marks and SGPA trend, fee breakdown and receipts, timetable and Mid-II schedule, notes and past papers, circulars, About MRCET, and the AI assistant.
- **Parent:** the child's overview, attendance, results, fees, circulars, mentor and college contacts, and the AI assistant.
- **Faculty:** follow-ups for students below 75%, today's classes, a class-wise marks and attendance grid, a timetable, an AI notice and parent-email drafter, and the AI assistant.
- **HOD:** a department dashboard with charts, at-risk students, a student profile drill-down, faculty, fee status, and the AI risk report.
- **Principal:** an institution overview, department comparison, placements, fee collection, grievances, and an AI executive summary.
- **Admin:** publish circulars, fee collection, grievances, user accounts, and the AI assistant.

## Deploy on Streamlit Community Cloud (recommended: new repo)
1. Create a new public GitHub repo, for example `mrcet-portal`.
2. Click **Add file → Upload files**. Drag in **everything inside** this folder: `app.py`, `agent/`, `views/`, `okf/`, `data/`, `tools/`, `.streamlit/`, `requirements.txt` and the rest. Then commit.
3. Go to share.streamlit.io and click **Create app**. Pick the repo, branch `main`, main file `app.py`.
4. Under **Advanced settings → Secrets**, paste:
   ```
   GEMINI_API_KEY = "your-key"
   GEMINI_MODEL = "gemini-3.5-flash-lite"
   ```
5. Click **Deploy**. To keep the address `mrcetagent.streamlit.app`, delete the old app first: open its **⋮ menu → Delete**, then use that URL for the new one.

## Run locally
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Changing the data
- **Students, marks and fees:** edit `tools/make_sample_data.py` and run it. You can also connect the real ERP in `agent/college_app.py`, keeping the same data shapes.
- **College facts:** edit the Markdown pages in `okf/`. Each page has a `source:` URL.
- **Notes and papers:** add PDF, MD or TXT files to `data/notes` or `data/question_papers`. Then, logged in as faculty, go to **AI Assistant → Knowledge base → Rebuild notes index**.

## Before real use
- Connect the college's real login (SSO or ERP) and the ERP API. The demo logins are for presentations only.
- Get approval from MRCET management before using real student data.
- Academic rules marked "verify" in `okf/academics/attendance-rules.md` must be checked against the official R22/R24 regulation PDFs.
