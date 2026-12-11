"""Connector to the college's existing app (fees, attendance, circulars, results).

This sample reads data/college_app/students.json. To use the real app,
replace the two methods below with HTTP calls to its API, for example:

    resp = requests.get(f"{API_URL}/students/{roll_no}", headers={"Authorization": f"Bearer {API_TOKEN}"})
    return resp.json()

Keep the same return shapes and nothing else in the agent needs to change.
"""
import json
import pathlib


class CollegeApp:
    def __init__(self, path="data/college_app/students.json"):
        data = json.loads(pathlib.Path(path).read_text(encoding="utf-8"))
        self.students = {s["roll_no"]: s for s in data["students"]}
        self.circulars = data.get("circulars", [])

    def student(self, roll_no):
        return self.students.get(roll_no)

    def section(self, section):
        return [s for s in self.students.values() if s["section"] == section]

    def sections(self):
        return sorted({s["section"] for s in self.students.values()})

    # ---------- what each role may see ----------
    def records_for(self, user):
        """Return the records this user is allowed to see, as text for the LLM."""
        role = user["role"]
        if role in ("student", "parent"):
            s = self.student(user.get("roll_no", ""))
            return [self._student_text(s)] if s else []
        if role == "faculty":
            return [self._section_text(user.get("section", ""))]
        if role == "admin":
            return [self._section_text(sec) for sec in self.sections()]
        return []

    def circulars_text(self):
        lines = [f"- {c['no']} ({c['date']}): {c['title']}" for c in self.circulars]
        return "Latest circulars in the college app:\n" + "\n".join(lines)

    @staticmethod
    def _student_text(s):
        att = ", ".join(f"{sub} {pct}%" for sub, pct in s["attendance"].items())
        res = ", ".join(f"{sub} {grade}" for sub, grade in s["results"].items())
        return (f"Student {s['name']} ({s['roll_no']}, {s['section']}). "
                f"Attendance: {att}. Fee due: Rs {s['fee_due']} by {s['fee_due_date']}. "
                f"Last semester results: {res}. (source: college app)")

    def _section_text(self, section):
        rows = self.section(section)
        if not rows:
            return f"No students found for section {section}."
        lines = []
        for s in rows:
            low = [f"{sub} {p}%" for sub, p in s["attendance"].items() if p < 75]
            avg = round(sum(s["attendance"].values()) / len(s["attendance"]))
            lines.append(f"- {s['roll_no']} {s['name']}: average {avg}%" + (f"; below 75% in {', '.join(low)}" if low else ""))
        return f"Section {section} attendance (source: college app):\n" + "\n".join(lines)
