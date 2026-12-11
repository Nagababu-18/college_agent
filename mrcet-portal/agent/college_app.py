"""The college's records (stand-in for the MRCET ERP / college app).

Reads data/college.json (DEMO data). To connect the real ERP, replace the
loading in __init__ with API calls that return the same shapes.
"""
import hashlib
import json
import pathlib

LOW = 75      # attendance needed for exams
DETAIN = 65   # below this: detained


def avg(values):
    values = list(values)
    return round(sum(values) / len(values)) if values else 0


class CollegeApp:
    def __init__(self, path="data/college.json"):
        self.data = json.loads(pathlib.Path(path).read_text(encoding="utf-8"))
        self.students = {s["roll_no"]: s for s in self.data["students"]}
        self.faculty = {f["id"]: f for f in self.data["faculty"]}
        self.users = {u["username"].lower(): u for u in self.data["users"]}
        self.sections = self.data["sections"]

    # ---------- login ----------
    def login(self, username, password):
        user = self.users.get(username.strip().lower())
        if user and user["password"] == hashlib.sha256(password.encode()).hexdigest():
            return {k: v for k, v in user.items() if k != "password"}
        return None

    # ---------- helpers ----------
    def student(self, roll):
        return self.students.get(roll)

    def in_section(self, section):
        return [s for s in self.students.values() if s["section"] == section]

    def in_dept(self, dept):
        return [s for s in self.students.values() if not dept or s["branch"] == dept]

    @staticmethod
    def overall_attendance(s):
        held = sum(v["held"] for v in s["attendance"].values())
        attended = sum(v["attended"] for v in s["attendance"].values())
        return round(100 * attended / held) if held else 0

    @staticmethod
    def low_subjects(s, limit=LOW):
        return {k: v["percent"] for k, v in s["attendance"].items() if v["percent"] < limit}

    def at_risk(self, students):
        rows = []
        for s in students:
            low = self.low_subjects(s)
            if low or s["fee"]["due"] > 50000 or (s["cgpa"] and s["cgpa"] < 6.5):
                rows.append(s)
        return rows

    # ---------- text for the AI, by role ----------
    def student_text(self, s):
        att = "; ".join(f"{k} {v['percent']}% ({v['attended']}/{v['held']})" for k, v in s["attendance"].items())
        marks = "; ".join(f"{k}: mid1 {v['mid1']}/30, mid2 {v['mid2']}/30, assignment {v['assignment']}/10, internal {v['internal_total']}/40" for k, v in s["marks"].items())
        res = "; ".join(f"Sem {r['semester']} SGPA {r['sgpa']}" + (f" ({r['backlogs']} backlog)" if r["backlogs"] else "") for r in s["results"]) or "No semester results yet"
        fee = s["fee"]
        pays = "; ".join(f"{p['date']} Rs {p['amount']} via {p['mode']} receipt {p['receipt']}" for p in fee["payments"])
        heads = ", ".join(f"{i['head']} Rs {i['amount']}" for i in fee["items"])
        lib = "; ".join(f"{b['title']} due {b['due']}" for b in s["library"]) or "none"
        mentor = self.faculty[s["mentor"]]["name"]
        return (f"STUDENT RECORD (college app): {s['name']}, roll {s['roll_no']}, {s['program']} {s['branch']}, {s['year']}, "
                f"section {s['section']}, regulation {s['regulation']}, {s['stay']}, mentor {mentor}.\n"
                f"Overall attendance {self.overall_attendance(s)}%. Subject attendance: {att}.\n"
                f"Internal marks: {marks}.\nResults: {res}. CGPA: {s['cgpa'] or 'not yet'}.\n"
                f"Fees {fee['academic_year']}: {heads}; total Rs {fee['total']}, paid Rs {fee['paid']}, due Rs {fee['due']} by {fee['due_date']}. Payments: {pays or 'none'}."
                + (f" Scholarship: {fee['scholarship']}." if fee["scholarship"] else "")
                + f"\nLibrary books: {lib}.")

    def timetable_text(self, section):
        sec = self.sections[section]
        rows = [f"{day}: " + ", ".join(f"{p} {sub}" for p, sub in zip(self.data["periods"], subs)) for day, subs in sec["timetable"].items()]
        return f"TIMETABLE {section} ({sec['room']}):\n" + "\n".join(rows)

    def class_text(self, students, title):
        lines = []
        for s in students:
            low = self.low_subjects(s)
            lines.append(f"- {s['roll_no']} {s['name']} ({s['section']}): attendance {self.overall_attendance(s)}%"
                         + (f", below 75% in {', '.join(f'{k} {v}%' for k, v in low.items())}" if low else "")
                         + f"; CGPA {s['cgpa'] or 'n/a'}; fee due Rs {s['fee']['due']}")
        return f"{title} (college app):\n" + "\n".join(lines)

    def circulars_text(self):
        c = "\n".join(f"- {x['date']} {x['no']}: {x['title']}" for x in self.data["circulars"])
        e = "\n".join(f"- {x['date']}: {x['subject']} ({x['session']})" for x in self.data["exam_schedule"])
        ev = "\n".join(f"- {x['date']}: {x['title']} at {x['venue']}" for x in self.data["events"])
        return f"LATEST CIRCULARS:\n{c}\nMID-II EXAM SCHEDULE:\n{e}\nUPCOMING EVENTS:\n{ev}"

    def institution_text(self):
        studs = list(self.students.values())
        by_dept = {}
        for s in studs:
            by_dept.setdefault(s["branch"], []).append(s)
        lines = [f"- {d}: {len(v)} students in demo data, avg attendance {avg(self.overall_attendance(s) for s in v)}%, "
                 f"fee due Rs {sum(s['fee']['due'] for s in v)}, at-risk {len(self.at_risk(v))}" for d, v in by_dept.items()]
        p = self.data["placements_summary"]
        pl = "; ".join(f"{d} {v['placed']}/{v['eligible']}" for d, v in p["by_dept"].items())
        g = "; ".join(f"{x['id']} {x['type']}: {x['text']} [{x['status']}]" for x in self.data["complaints"])
        return ("INSTITUTION SUMMARY (college app, demo data):\n" + "\n".join(lines)
                + f"\nTotal fee collected Rs {sum(s['fee']['paid'] for s in studs)}, outstanding Rs {sum(s['fee']['due'] for s in studs)}."
                + f"\nPlacements batch {p['batch']} (sample figures): {pl}. Top recruiters: {', '.join(p['top_recruiters'])}."
                + f"\nGrievances: {g}")

    def records_for(self, user):
        role = user["role"]
        if role in ("student", "parent"):
            s = self.student(user.get("roll_no", ""))
            return [self.student_text(s), self.timetable_text(s["section"])] if s else []
        if role == "faculty":
            out = []
            for sec in user.get("sections", []):
                out.append(self.class_text(self.in_section(sec), f"SECTION {sec} STUDENTS"))
            f = self.faculty.get(user.get("faculty_id"), {})
            out.append(f"FACULTY: {f.get('name')} teaches {', '.join(f.get('subjects', []))} in {', '.join(f.get('sections', []))}.")
            return out
        if role == "hod":
            return [self.class_text(self.in_dept(user["dept"]), f"DEPARTMENT {user['dept']} STUDENTS")]
        if role in ("principal", "admin"):
            return [self.institution_text(), self.class_text(self.students.values(), "ALL STUDENTS")]
        return []
