"""Generates data/college.json: DEMO data for the MRCET portal.

Everything here is fictional sample data (students, marks, fees, timetables).
Real college facts live in okf/ (from the public MRCET website).
Run:  python tools/make_sample_data.py
"""
import hashlib
import json
import pathlib
import random

random.seed(2026)
OUT = pathlib.Path(__file__).resolve().parent.parent / "data" / "college.json"


def pw(raw):
    return hashlib.sha256(raw.encode()).hexdigest()


SUBJECTS = {
    "CSE-III-A": [("DBMS", "F01"), ("Data Mining", "F01"), ("Compiler Design", "F02"), ("Computer Networks", "F02"), ("Software Engineering", "F03")],
    "CSE-III-B": [("DBMS", "F01"), ("Data Mining", "F01"), ("Compiler Design", "F02"), ("Computer Networks", "F02"), ("Software Engineering", "F03")],
    "AIML-III-A": [("Machine Learning", "F03"), ("Deep Learning", "F03"), ("DBMS", "F01"), ("Natural Language Processing", "F06"), ("Computer Networks", "F02")],
    "ECE-III-A": [("VLSI Design", "F04"), ("Digital Signal Processing", "F04"), ("Microprocessors", "F07"), ("Antennas & Wave Propagation", "F07"), ("Control Systems", "F04")],
    "MTECH-CSE-I": [("Advanced Algorithms", "F05"), ("Machine Learning", "F05"), ("Cloud Computing", "F06"), ("Research Methodology", "F05")],
}
SECTION_INFO = {
    "CSE-III-A": ("B.Tech", "CSE", "III Year · Sem I", "Room A-304"),
    "CSE-III-B": ("B.Tech", "CSE", "III Year · Sem I", "Room A-305"),
    "AIML-III-A": ("B.Tech", "CSE (AI&ML)", "III Year · Sem I", "Room B-210"),
    "ECE-III-A": ("B.Tech", "ECE", "III Year · Sem I", "Room C-108"),
    "MTECH-CSE-I": ("M.Tech", "CSE", "I Year · Sem I", "PG Block 2"),
}
FACULTY = [
    {"id": "F01", "name": "Dr. K. Srinivas", "designation": "Associate Professor", "dept": "CSE", "email": "f01.demo@mrcet.example"},
    {"id": "F02", "name": "Mrs. P. Lavanya", "designation": "Assistant Professor", "dept": "CSE", "email": "f02.demo@mrcet.example"},
    {"id": "F03", "name": "Mr. R. Vamshi Krishna", "designation": "Assistant Professor", "dept": "CSE (AI&ML)", "email": "f03.demo@mrcet.example"},
    {"id": "F04", "name": "Dr. S. Anitha", "designation": "Professor", "dept": "ECE", "email": "f04.demo@mrcet.example"},
    {"id": "F05", "name": "Dr. M. Ravi Kumar", "designation": "Professor", "dept": "CSE", "email": "f05.demo@mrcet.example"},
    {"id": "F06", "name": "Ms. T. Harika", "designation": "Assistant Professor", "dept": "CSE (AI&ML)", "email": "f06.demo@mrcet.example"},
    {"id": "F07", "name": "Mr. B. Naveen", "designation": "Assistant Professor", "dept": "ECE", "email": "f07.demo@mrcet.example"},
]
STUDENTS = [
    ("MR23CSE001", "Anjali Reddy", "F", "CSE-III-A", 0.93, 8.9, "Hostel", "Kompally"),
    ("MR23CSE002", "Kiran Kumar", "M", "CSE-III-A", 0.72, 6.8, "Day scholar", "Bowenpally"),
    ("MR23CSE003", "Sai Teja", "M", "CSE-III-A", 0.63, 6.1, "Day scholar", "Medchal"),
    ("MR23CSE004", "Divya Sri", "F", "CSE-III-A", 0.88, 8.2, "Day scholar", "Secunderabad"),
    ("MR23CSE061", "Rahul Varma", "M", "CSE-III-B", 0.81, 7.6, "Hostel", "Warangal"),
    ("MR23AIM014", "Sneha Patil", "F", "AIML-III-A", 0.95, 9.3, "Day scholar", "Kukatpally"),
    ("MR23AIM027", "Mohammed Arif", "M", "AIML-III-A", 0.78, 7.1, "Day scholar", "Alwal"),
    ("MR23ECE033", "Harsha Vardhan", "M", "ECE-III-A", 0.69, 6.6, "Hostel", "Nalgonda"),
    ("MR25MTC005", "Lakshmi Prasanna", "F", "MTECH-CSE-I", 0.91, 8.7, "Day scholar", "Miyapur"),
    ("MR25MTC011", "Venkatesh Goud", "M", "MTECH-CSE-I", 0.84, 7.9, "Day scholar", "Dulapally"),
]
PERIODS = ["09:30-10:20", "10:20-11:10", "11:20-12:10", "12:10-13:00", "13:40-14:30", "14:30-15:20"]
DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat"]


def timetable(section):
    subs = [s for s, _ in SUBJECTS[section]]
    lab = {"CSE-III-A": "DBMS Lab", "CSE-III-B": "CN Lab", "AIML-III-A": "ML Lab", "ECE-III-A": "VLSI Lab", "MTECH-CSE-I": "Research Seminar"}[section]
    table = {}
    for d, day in enumerate(DAYS):
        row = []
        for p in range(6):
            if day == "Sat" and p >= 4:
                row.append("CRT / Clubs")
            elif (d + p) % 7 == 5 and p >= 4:
                row.append(lab)
            else:
                row.append(subs[(d * 2 + p) % len(subs)])
        table[day] = row
    return table


def student_record(roll, name, gender, section, att_level, cgpa, stay, town):
    program, branch, year, room = SECTION_INFO[section]
    attendance, marks = {}, {}
    for sub, fid in SUBJECTS[section]:
        held = random.randint(38, 46)
        pct = min(0.99, max(0.5, random.gauss(att_level, 0.05)))
        attended = round(held * pct)
        attendance[sub] = {"held": held, "attended": attended, "percent": round(100 * attended / held), "faculty": fid}
        base = cgpa / 10
        mid1 = max(8, min(30, round(random.gauss(30 * base, 3))))
        mid2 = max(8, min(30, round(random.gauss(30 * base, 3))))
        assign = max(5, min(10, round(random.gauss(10 * base, 1))))
        marks[sub] = {"mid1": mid1, "mid2": mid2, "assignment": assign, "internal_total": min(40, round((mid1 + mid2) / 2 * 30 / 30) + assign)}
    sems = 2 if program == "M.Tech" else 4
    history = []
    for s in range(1, sems + 1):
        sgpa = round(max(5.0, min(9.9, random.gauss(cgpa, 0.35))), 2)
        history.append({"semester": s, "sgpa": sgpa, "backlogs": 1 if sgpa < 6.3 else 0})
    if program == "M.Tech":
        history = history[:0]  # first semester running, no results yet
    annual = 60000 if program == "M.Tech" else 99800
    extras = {"Hostel": 85000, "Day scholar": 0}[stay]
    transport = 0 if stay == "Hostel" else 18000
    total = annual + extras + transport
    paid_frac = {0.63: 0.4, 0.72: 0.6, 0.69: 0.55}.get(att_level, 1.0 if random.random() > 0.3 else 0.7)
    paid = round(total * paid_frac / 100) * 100
    payments = []
    remaining, n = paid, 1
    for date, share in [("2026-07-08", 0.6), ("2026-09-15", 0.4)]:
        if remaining <= 0:
            break
        amt = remaining if share == 0.4 else round(paid * share / 100) * 100
        payments.append({"date": date, "amount": amt, "mode": random.choice(["UPI", "Net banking", "Card"]), "receipt": f"MRCET/26/{roll[-3:]}{n:02d}"})
        remaining -= amt
        n += 1
    fee = {
        "academic_year": "2026-27",
        "items": [{"head": "Tuition fee", "amount": annual}] + ([{"head": "Hostel & mess", "amount": extras}] if extras else []) + ([{"head": "Transport", "amount": transport}] if transport else []),
        "total": total, "paid": paid, "due": total - paid, "due_date": "2027-01-10",
        "payments": payments,
        "scholarship": "Telangana ePASS applied" if att_level < 0.7 else None,
    }
    library = []
    if random.random() > 0.3:
        library.append({"title": random.choice(["Database System Concepts", "Data Mining: Concepts and Techniques", "Computer Networks (Tanenbaum)", "Pattern Recognition and ML", "Digital Signal Processing (Proakis)"]), "issued": "2026-11-20", "due": "2026-12-20", "fine": 0})
    return {
        "roll_no": roll, "name": name, "gender": gender, "program": program, "branch": branch, "section": section,
        "year": year, "classroom": room, "regulation": "R22" if program == "B.Tech" else "R24", "stay": stay,
        "hometown": town, "mentor": SUBJECTS[section][0][1], "phone": "+91 9XXXX XXXXX", "email": f"{roll.lower()}@student.mrcet.example",
        "attendance": attendance, "marks": marks, "results": history,
        "cgpa": round(sum(h["sgpa"] for h in history) / len(history), 2) if history else None,
        "fee": fee, "library": library,
        "parent": {"id": "P" + roll, "name": f"Mr./Mrs. {name.split()[-1]} (parent)", "relation": "Parent"},
    }


def main():
    students = [student_record(*s) for s in STUDENTS]
    users = []
    for s in students:
        users.append({"username": s["roll_no"], "password": pw("student@123"), "role": "student", "name": s["name"], "roll_no": s["roll_no"]})
        users.append({"username": s["parent"]["id"], "password": pw("parent@123"), "role": "parent", "name": s["parent"]["name"], "roll_no": s["roll_no"]})
    for f in FACULTY:
        sections = sorted({sec for sec, subs in SUBJECTS.items() for _, fid in subs if fid == f["id"]})
        f["sections"] = sections
        f["subjects"] = sorted({sub for sec, subs in SUBJECTS.items() for sub, fid in subs if fid == f["id"]})
        users.append({"username": f["id"], "password": pw("faculty@123"), "role": "faculty", "name": f["name"], "faculty_id": f["id"], "sections": sections})
    users += [
        {"username": "hod.cse", "password": pw("hod@123"), "role": "hod", "name": "HOD – CSE (demo login)", "dept": "CSE"},
        {"username": "hod.ece", "password": pw("hod@123"), "role": "hod", "name": "HOD – ECE (demo login)", "dept": "ECE"},
        {"username": "principal", "password": pw("principal@123"), "role": "principal", "name": "Principal (demo login)"},
        {"username": "admin", "password": pw("admin@123"), "role": "admin", "name": "Admin office (demo login)"},
    ]
    data = {
        "_note": "DEMO DATA ONLY. All students, marks, fees and staff accounts are fictional. Real college facts are in okf/.",
        "college": "Malla Reddy College of Engineering & Technology (MRCET), Autonomous",
        "academic_year": "2026-27",
        "periods": PERIODS,
        "sections": {k: {"program": v[0], "branch": v[1], "year": v[2], "room": v[3],
                          "subjects": [{"name": s, "faculty": f} for s, f in SUBJECTS[k]], "timetable": timetable(k)}
                     for k, v in SECTION_INFO.items()},
        "faculty": FACULTY,
        "students": students,
        "users": users,
        "circulars": [
            {"no": "MRCET/EXAM/2026/112", "date": "2026-12-05", "title": "Mid-II examinations (B.Tech III year) from 22 Dec 2026", "for": "students", "category": "Exams"},
            {"no": "MRCET/ACAD/2026/098", "date": "2026-12-03", "title": "Last date for attendance condonation requests: 18 Dec 2026", "for": "students", "category": "Academics"},
            {"no": "MRCET/TPO/2026/045", "date": "2026-12-01", "title": "CRT Phase II for 2028 batch starts 15 Dec 2026", "for": "students", "category": "Placements"},
            {"no": "MRCET/ACCT/2026/031", "date": "2026-11-28", "title": "Second instalment of fee due by 10 Jan 2027", "for": "all", "category": "Fees"},
            {"no": "MRCET/ADMIN/2026/077", "date": "2026-11-25", "title": "Sankranti holidays: 12-16 Jan 2027", "for": "all", "category": "Holidays"},
            {"no": "MRCET/IIC/2026/019", "date": "2026-11-20", "title": "Smart India Hackathon internal round on 19 Dec 2026", "for": "students", "category": "Events"},
        ],
        "exam_schedule": [
            {"date": "2026-12-22", "session": "FN 10:00-11:30", "subject": "DBMS / VLSI Design / Advanced Algorithms"},
            {"date": "2026-12-23", "session": "FN 10:00-11:30", "subject": "Data Mining / DSP / Machine Learning"},
            {"date": "2026-12-24", "session": "FN 10:00-11:30", "subject": "Compiler Design / Microprocessors / Cloud Computing"},
            {"date": "2026-12-26", "session": "FN 10:00-11:30", "subject": "Computer Networks / Antennas / Research Methodology"},
            {"date": "2026-12-27", "session": "FN 10:00-11:30", "subject": "Software Engineering / NLP / Control Systems"},
        ],
        "events": [
            {"date": "2026-12-19", "title": "Smart India Hackathon – internal round", "venue": "Seminar Hall 1"},
            {"date": "2027-01-08", "title": "Tech fest (Espirito) – CSE association", "venue": "Main Auditorium"},
            {"date": "2027-02-14", "title": "Annual sports meet", "venue": "College grounds"},
        ],
        "placements_summary": {
            "_note": "Sample figures for the demo, not official MRCET statistics.",
            "batch": "2026",
            "by_dept": {"CSE": {"eligible": 410, "placed": 302}, "CSE (AI&ML)": {"eligible": 290, "placed": 214},
                        "CSE (DS)": {"eligible": 230, "placed": 160}, "ECE": {"eligible": 285, "placed": 171}, "MBA": {"eligible": 220, "placed": 118}},
            "top_recruiters": ["Amazon", "Deloitte", "Cognizant", "TCS", "Capgemini", "Tech Mahindra", "HCL", "Virtusa", "GlobalLogic", "UST Global"],
        },
        "complaints": [
            {"id": "GRV-1021", "date": "2026-12-04", "type": "Transport", "text": "Bus route 7 is late most mornings", "status": "Open"},
            {"id": "GRV-1017", "date": "2026-11-29", "type": "Hostel", "text": "Wi-Fi slow in boys hostel block B", "status": "In progress"},
            {"id": "GRV-1009", "date": "2026-11-21", "type": "Academics", "text": "Request extra lab hours before Mid-II", "status": "Resolved"},
        ],
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"Wrote {OUT} with {len(students)} students, {len(FACULTY)} faculty, {len(users)} logins")


if __name__ == "__main__":
    main()
