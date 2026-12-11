"""The hybrid college agent: router -> OKF / RAG / college app -> LLM with a role prompt."""
import datetime
import json
import os
import re

from .college_app import CollegeApp
from .llm import LLM
from .okf import OKF
from .prompts import COMMON, ROLE_PROMPTS, ROUTER_PROMPT
from .rag import RAG

STUDY = re.compile(r"\b(notes?|unit|explain|syllabus|topic|question papers?|important questions|previous|past papers?|define|algorithm|example|normali[sz]ation|regression|crc|apriori)\b", re.I)
PERSONAL = re.compile(r"\b(can i|am i|do i|my|mine|our|son|daughter|child|ward|attendance|section|class|students?|due|results?|marks|grade|cgpa|sgpa|circulars?|timetable|schedule|today|tomorrow|events?|department|summary|report|risk|defaulters?|grievances?|placed|placement stats|library books?)\b", re.I)
RULES = re.compile(r"\b(rule|policy|minimum|allowed|eligible|condonation|fee|fees|exam|hod|head|principal|contact|timings?|hostel|library|transport|bus|scholarship|admission|intake|programmes?|courses?|naac|nba|nirf|placements?|tpo|ragging|mtech|m\.tech|about|mrcet|can i)\b", re.I)


class CollegeAgent:
    def __init__(self, base=".", api_key=None):
        os.chdir(base)
        self.college = os.getenv("COLLEGE_NAME", "Malla Reddy College of Engineering & Technology (MRCET), Hyderabad")
        self.llm = LLM(api_key=api_key)
        self.okf = OKF("okf")
        self.rag = RAG(llm=self.llm)
        self.app = CollegeApp()

    # ---------- 1. route ----------
    def route(self, question, user):
        if self.llm.available:
            try:
                catalog = json.dumps(self.okf.catalog(user["role"]))
                plan = self.llm.generate(ROUTER_PROMPT.format(catalog=catalog), question, json_mode=True, temperature=0)
                plan["okf_pages"] = [s for s in plan.get("okf_pages", []) if s in self.okf.pages][:3]
                if plan.get("okf") and not plan["okf_pages"]:
                    plan["okf_pages"] = self.okf.keyword_pick(question, user["role"])
                plan["mode"] = "llm"
                return plan
            except Exception as exc:
                print(f"[router] falling back to keywords: {exc}")
        okf_pages = self.okf.keyword_pick(question, user["role"])
        plan = {
            "okf": bool(RULES.search(question)) and bool(okf_pages),
            "rag": bool(STUDY.search(question)),
            "college_app": bool(PERSONAL.search(question)) and user["role"] != "guest",
            "okf_pages": okf_pages,
            "reason": "keyword rules (offline mode)",
            "mode": "keywords",
        }
        if not (plan["okf"] or plan["rag"] or plan["college_app"]):
            plan["okf"], plan["rag"] = bool(okf_pages), not okf_pages
        return plan

    # ---------- 2. gather ----------
    def gather(self, question, user, plan):
        context, sources = [], []
        if plan.get("college_app"):
            records = self.app.records_for(user)
            if re.search(r"circular|notice|exam|schedule|event|holiday|hackathon|mid", question, re.I):
                records.insert(0, self.app.circulars_text())
            context += records
            if records:
                sources.append("College app (API)")
        if plan.get("okf"):
            for page in self.okf.read(plan["okf_pages"], user["role"]):
                context.append(page.text())
                sources.append(f"OKF: okf/{page.path}")
        if plan.get("rag"):
            for hit in self.rag.search(question):
                context.append(f"[{hit['source']}, page {hit['page']}]\n{hit['text']}")
                sources.append(f"RAG: {hit['source']} p.{hit['page']} (score {hit['score']})")
        return context, sources

    # ---------- 3. answer ----------
    def answer(self, question, user, history=None):
        plan = self.route(question, user)
        context, sources = self.gather(question, user, plan)
        if not context:
            return {"answer": "I couldn't find this in the college data. Please contact the college office.",
                    "plan": plan, "sources": []}
        if not self.llm.available:
            text = ("**Offline demo mode** (no Gemini key): here is what I found.\n\n"
                    + "\n\n---\n\n".join(context[:4]))
            return {"answer": text, "plan": plan, "sources": sources}
        system = COMMON.format(college=self.college, today=datetime.date.today().strftime("%d %b %Y")) + "\n\n" + ROLE_PROMPTS[user["role"]]
        recent = ""
        if history:
            recent = "Recent conversation:\n" + "\n".join(f"{m['role']}: {m['content'][:400]}" for m in history[-4:]) + "\n\n"
        prompt = (f"{recent}User: {user.get('name', '')} (role: {user['role']})\n\n"
                  f"CONTEXT:\n" + "\n\n---\n\n".join(context) + f"\n\nQUESTION: {question}")
        try:
            text = self.llm.generate(system, prompt)
        except Exception as exc:
            text = f"The AI service is not responding right now: {str(exc)[:400]}\n\nHere is what I found:\n\n" + context[0]
        return {"answer": text, "plan": plan, "sources": sources}
