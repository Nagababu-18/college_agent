"""Look and feel: CSS theme and small HTML components."""
import html

import streamlit as st

NAVY, RED, GOLD, GREEN, AMBER, INK, MUTED = "#0B1F4B", "#C8102E", "#F2A900", "#12805C", "#C77700", "#14213D", "#5B6782"

CSS = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@500;600;700;800&family=Inter:wght@400;500;600&display=swap');
html, body, [class*="css"], .stMarkdown, .stText, p, li, label, input, textarea, button {{ font-family: 'Inter', system-ui, sans-serif; }}
h1, h2, h3, h4, .brand, .stat .v {{ font-family: 'Plus Jakarta Sans', 'Inter', sans-serif !important; }}
.stApp {{ background: #F4F6FB; }}
.block-container {{ padding-top: 1.6rem; padding-bottom: 3rem; max-width: 1280px; }}
#MainMenu, footer, [data-testid="stToolbar"] {{ visibility: hidden; }}
[data-testid="stSidebar"] {{ background: linear-gradient(180deg, {NAVY} 0%, #132E6B 100%); }}
[data-testid="stSidebar"] * {{ color: #E8EDF8 !important; }}
[data-testid="stSidebar"] .stRadio label {{ padding: 8px 10px; border-radius: 10px; margin: 1px 0; width: 100%; }}
[data-testid="stSidebar"] .stRadio label:hover {{ background: rgba(255,255,255,.08); }}
[data-testid="stSidebar"] .stRadio [aria-checked="true"] + div, [data-testid="stSidebar"] .stRadio label:has(input:checked) {{ background: rgba(242,169,0,.18); }}
[data-testid="stSidebar"] .stRadio [role="radiogroup"] label > div:first-child {{ display:none; }}
[data-testid="stSidebar"] .stButton button {{ background: rgba(255,255,255,.08); border: 1px solid rgba(255,255,255,.2); width: 100%; }}
.brand {{ display:flex; gap:12px; align-items:center; margin-bottom: 14px; }}
.brand .logo {{ width:44px; height:44px; border-radius:12px; background:{RED}; display:grid; place-items:center; font-weight:800; color:#fff !important; font-size:15px; letter-spacing:.5px; }}
.brand .t1 {{ font-weight:800; font-size:17px; line-height:1.1; }}
.brand .t2 {{ font-size:11.5px; opacity:.75; }}
.who {{ background: rgba(255,255,255,.07); border:1px solid rgba(255,255,255,.12); border-radius:14px; padding:12px; display:flex; gap:10px; align-items:center; margin: 6px 0 14px; }}
.avatar {{ width:40px; height:40px; border-radius:50%; background:{GOLD}; color:{NAVY} !important; display:grid; place-items:center; font-weight:800; flex:none; }}
.who .n {{ font-weight:700; font-size:14px; line-height:1.2; }}
.who .r {{ font-size:11.5px; opacity:.8; }}
.topbar {{ display:flex; justify-content:space-between; align-items:flex-end; gap:12px; flex-wrap:wrap; margin-bottom: 18px; }}
.topbar h1 {{ font-size: 30px; margin:0; color:{INK}; font-weight:800; }}
.topbar .sub {{ color:{MUTED}; font-size:14px; margin-top:2px; }}
.chip {{ display:inline-block; padding:4px 11px; border-radius:999px; font-size:12px; font-weight:600; background:#E6ECFA; color:{NAVY}; margin: 0 4px 4px 0; }}
.chip.red {{ background:#FCE4E8; color:{RED}; }} .chip.green {{ background:#DDF3EA; color:{GREEN}; }} .chip.amber {{ background:#FFF1D6; color:{AMBER}; }}
.stat {{ background:#fff; border-radius:16px; padding:16px 18px; box-shadow: 0 6px 22px rgba(20,33,61,.06); border-top: 4px solid {NAVY}; height: 100%; }}
.stat .l {{ color:{MUTED}; font-size:13px; font-weight:600; }}
.stat .v {{ font-size:28px; font-weight:800; color:{INK}; margin-top:2px; }}
.stat .s {{ font-size:12.5px; color:{MUTED}; margin-top:2px; }}
.card {{ background:#fff; border-radius:16px; padding:18px 20px; box-shadow: 0 6px 22px rgba(20,33,61,.06); margin-bottom: 16px; }}
.card h3 {{ margin:0 0 10px; font-size:17px; color:{INK}; }}
.bar {{ margin: 9px 0; }}
.bar .row {{ display:flex; justify-content:space-between; font-size:13.5px; color:{INK}; margin-bottom:4px; }}
.bar .track {{ height:10px; border-radius:6px; background:#EDF0F7; overflow:hidden; position:relative; }}
.bar .fill {{ height:100%; border-radius:6px; }}
.bar .mark {{ position:absolute; top:-3px; bottom:-3px; width:2px; background:{INK}; opacity:.35; left:75%; }}
.alert {{ border-radius:14px; padding:12px 16px; margin-bottom:12px; font-size:14px; border:1px solid; }}
.alert.red {{ background:#FFF1F3; border-color:#F7C2CB; color:#8A1022; }}
.alert.amber {{ background:#FFF8EA; border-color:#F5D9A0; color:#7A4A00; }}
.alert.green {{ background:#EEFAF4; border-color:#BFE7D4; color:#0B5E43; }}
.list-item {{ display:flex; gap:12px; padding:10px 0; border-bottom:1px solid #EEF1F6; font-size:14px; }}
.list-item:last-child {{ border-bottom:none; }}
.list-item .d {{ min-width:86px; color:{MUTED}; font-size:12.5px; font-weight:600; }}
.tt {{ width:100%; border-collapse:separate; border-spacing:4px; font-size:13px; }}
.tt th {{ color:{MUTED}; font-weight:600; text-align:left; padding:4px 6px; }}
.tt td {{ background:#F1F4FB; border-radius:8px; padding:8px 8px; color:{INK}; }}
.tt td.lab {{ background:#FFF1D6; }} .tt td.crt {{ background:#E5F4EE; }} .tt tr.today td {{ outline: 2px solid {GOLD}; }}
.hero {{ background: radial-gradient(1200px 400px at 10% 0%, #1E3F8F 0%, {NAVY} 55%, #071533 100%); border-radius:24px; padding:38px 36px; color:#fff; min-height: 560px; position:relative; overflow:hidden; }}
.hero h1 {{ color:#fff; font-size:38px; line-height:1.1; margin: 18px 0 10px; font-weight:800; }}
.hero p {{ color:#C9D3E6; font-size:16px; }}
.hero .f {{ display:flex; gap:10px; align-items:flex-start; margin:12px 0; color:#E8EDF8; font-size:15px; }}
.hero .f b {{ color:#fff; }}
.hero .dot {{ width:28px; height:28px; border-radius:8px; display:grid; place-items:center; flex:none; font-weight:800; color:{NAVY}; }}
.hero .badges span {{ display:inline-block; margin:0 6px 6px 0; padding:5px 12px; border-radius:999px; background:rgba(255,255,255,.12); font-size:12.5px; font-weight:600; color:#fff; }}
.hero .ring {{ position:absolute; right:-80px; bottom:-80px; width:260px; height:260px; border-radius:50%; border: 36px solid rgba(242,169,0,.18); }}
.login-card {{ background:#fff; border-radius:24px 24px 0 0; padding:30px 30px 6px; box-shadow: 0 10px 40px rgba(20,33,61,.10); }}
[data-testid="stForm"] {{ background:#fff; border:none; border-radius:0 0 24px 24px; padding: 10px 30px 26px; box-shadow: 0 18px 40px rgba(20,33,61,.10); margin-top:-16px; }}
.login-card h2 {{ margin:0; color:{INK}; font-weight:800; }}
.muted {{ color:{MUTED}; font-size:13.5px; }}
.stButton button[kind="primary"], .stFormSubmitButton button {{ background:{RED}; border:none; border-radius:12px; font-weight:700; }}
.stButton button {{ border-radius:12px; }}
[data-testid="stChatMessage"] {{ background:#fff; border-radius:16px; box-shadow: 0 4px 16px rgba(20,33,61,.05); }}
[data-testid="stMetric"] {{ background:#fff; border-radius:16px; padding:12px 16px; box-shadow: 0 6px 22px rgba(20,33,61,.06); }}
.demo-note {{ font-size:12px; color:{MUTED}; margin-top:24px; }}
@media (max-width: 700px) {{ .topbar h1 {{ font-size:24px; }} .hero {{ min-height:auto; }} .hero h1 {{ font-size:28px; }} }}
</style>
"""


def inject():
    st.markdown(CSS, unsafe_allow_html=True)


def esc(x):
    return html.escape(str(x))


def topbar(title, sub="", chips=()):
    chip_html = "".join(f'<span class="chip {c}">{esc(t)}</span>' for t, c in chips)
    st.markdown(f'<div class="topbar"><div><h1>{esc(title)}</h1><div class="sub">{esc(sub)}</div></div><div>{chip_html}</div></div>',
                unsafe_allow_html=True)


def stat(col, label, value, sub="", color=NAVY):
    col.markdown(f'<div class="stat" style="border-top-color:{color}"><div class="l">{esc(label)}</div>'
                 f'<div class="v">{esc(value)}</div><div class="s">{esc(sub)}</div></div>', unsafe_allow_html=True)


def bar_color(pct):
    return GREEN if pct >= 75 else (AMBER if pct >= 65 else RED)


def bars(items, mark75=True):
    """items: list of (label, percent, right_text)"""
    out = []
    for label, pct, right in items:
        out.append(f'<div class="bar"><div class="row"><span>{esc(label)}</span><span><b>{esc(right)}</b></span></div>'
                   f'<div class="track"><div class="fill" style="width:{max(2, min(100, pct))}%;background:{bar_color(pct)}"></div>'
                   + ('<div class="mark"></div>' if mark75 else '') + '</div></div>')
    return "".join(out)


def card(title, body_html):
    st.markdown(f'<div class="card"><h3>{esc(title)}</h3>{body_html}</div>', unsafe_allow_html=True)


def alert(text, kind="amber"):
    st.markdown(f'<div class="alert {kind}">{text}</div>', unsafe_allow_html=True)


def list_items(rows):
    """rows: list of (left_small, main_html)"""
    return "".join(f'<div class="list-item"><div class="d">{esc(d)}</div><div>{m}</div></div>' for d, m in rows)


def rupees(n):
    s = str(int(n))
    if len(s) > 3:
        head, tail = s[:-3], s[-3:]
        parts = []
        while len(head) > 2:
            parts.insert(0, head[-2:])
            head = head[:-2]
        if head:
            parts.insert(0, head)
        s = ",".join(parts) + "," + tail
    return "₹" + s


def initials(name):
    words = [w for w in name.replace(".", " ").split() if w[0].isalpha() and w.lower() not in ("dr", "mr", "mrs", "ms")]
    return "".join(w[0] for w in words[:2]).upper() or "U"
