"""Doc 1 (beginner edition): diagram-first, ~7 pages."""
from common import *
from doc1_architecture import local_svg

EMO = 'font-family="Segoe UI Emoji,Segoe UI Symbol,sans-serif"'


def t(x, y, s, size=14, weight=400, fill="#1b2430", anchor="middle", italic=False):
    st = ' font-style="italic"' if italic else ""
    return f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" font-weight="{weight}" fill="{fill}"{st} {FONT}>{s}</text>'


def emo(x, y, ch, size=38):
    return f'<text x="{x}" y="{y}" text-anchor="middle" font-size="{size}" {EMO}>{ch}</text>'


def rect(x, y, w, h, fill, stroke, r=12, sw=2, dash=False):
    d = ' stroke-dasharray="8 6"' if dash else ""
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}/>'


def svg(h, inner, w=1000):
    return f'<svg viewBox="0 0 {w} {h}" width="100%" xmlns="http://www.w3.org/2000/svg">{SVG_DEFS}{"".join(inner)}</svg>'


# ---------------------------------------------------------------- 1. big picture
def big_picture_svg():
    steps = [("🏪", "1. Data is created", ["Shops, apps, ERP,", "CRM, Excel files"], "#e8eef7", "#5d7299"),
             ("⚙️", "2. Data is cleaned", ["ETL: copy, fix,", "combine (ADF)"], "#e3f4f0", "#2a9d8f"),
             ("🗄️", "3. Data is stored", ["Database /", "data warehouse"], "#e9f1fb", "#2f6fb0"),
             ("📊", "4. Reports are built", ["Power BI pulls data", "and makes visuals"], "#fff6d6", "#c08f00"),
             ("👔", "5. People decide", ["Managers read", "dashboards and act"], "#e6f5e8", "#3c8d4a")]
    s = []
    w, g, y, h = 164, 40, 90, 210
    # group labels
    s.append(rect(214, 22, 368, 40, "#eef6f5", "#2a9d8f", r=20, sw=1.5))
    s.append(t(398, 48, "DATA ENGINEER's job", 15, 700, "#1f7a70"))
    s.append(rect(622, 22, 164, 40, "#F2C811", "#c08f00", r=20, sw=1.5))
    s.append(t(704, 48, "YOUR job ★", 15, 800, "#0f3d6e"))
    s.append(rect(826, 22, 164, 40, "#e6f5e8", "#3c8d4a", r=20, sw=1.5))
    s.append(t(908, 48, "Business users", 15, 700, "#2d6e38"))
    for i, (e, title, sub, f, st) in enumerate(steps):
        x = 10 + i * (w + g)
        sw = 4 if i == 3 else 2
        s.append(rect(x, y, w, h, f, st, r=16, sw=sw))
        s.append(emo(x + w / 2, y + 70, e, 44))
        s.append(t(x + w / 2, y + 120, title, 16, 700))
        s.append(t(x + w / 2, y + 150, sub[0], 13.5, 400, "#5b6675"))
        s.append(t(x + w / 2, y + 170, sub[1], 13.5, 400, "#5b6675"))
        if i < 4:
            s.append(svg_arrow(x + w + 3, y + h / 2, x + w + g - 4, y + h / 2))
    # analogy row
    s.append(t(500, 345, "Think of it like a restaurant", 16, 700, "#0f3d6e"))
    ana = [("🌾", "Farm", "raw ingredients"), ("🔪", "Kitchen prep", "wash, cut, sort"), ("🧊", "Store room", "ready to use"),
           ("🍳", "Chef plates it", "beautiful dish"), ("🍽️", "Customer eats", "enjoys + orders more")]
    for i, (e, a, b) in enumerate(ana):
        x = 10 + i * (w + g) + w / 2
        s.append(emo(x, 400, e, 34))
        s.append(t(x, 432, a, 14.5, 700, "#c08f00" if i == 3 else "#1b2430"))
        s.append(t(x, 452, b, 12.5, 400, "#5b6675"))
        if i < 4:
            s.append(t(x + (w + g) / 2, 395, "→", 22, 400, "#9aa6b8"))
    return svg(470, s)


# ---------------------------------------------------------------- 2. inside power bi
def inside_pbi_svg():
    steps = [("1", "Connect", "Get Data → SQL Server", "pick the tables / views you need", "#1f6fb2"),
             ("2", "Clean", "Power Query", "fix names, data types, remove junk", "#2a9d8f"),
             ("3", "Relate", "Model view", "link Sales ↔ Product ↔ Date", "#7b4fc4"),
             ("4", "Calculate", "DAX", "Total Sales = SUM(Sales[Amount])", "#c08f00"),
             ("5", "Visualize", "Report view", "cards, charts, tables, slicers", "#d27300"),
             ("6", "Share", "Power BI Service", "publish, auto-refresh, give access", "#3c8d4a")]
    pos = [(10, 20), (350, 20), (690, 20), (690, 230), (350, 230), (10, 230)]
    w, h = 300, 160
    s = ['<path d="M2,2 H998 V402 H335 V207 H2 Z" fill="#fffbea" stroke="#F2C811" stroke-width="2" stroke-dasharray="8 6" stroke-linejoin="round"/>',
         t(990, 420, "steps 1–5: on your laptop · Power BI Desktop (free)", 12, 600, "#b07d00", "end", True)]
    for (n, title, tool, ex, c), (x, y) in zip(steps, pos):
        s.append(rect(x, y, w, h, "#fff", c, r=14, sw=2.5))
        s.append(f'<circle cx="{x+36}" cy="{y+40}" r="22" fill="{c}"/>')
        s.append(t(x + 36, y + 47, n, 20, 800, "#fff"))
        s.append(t(x + 72, y + 38, title, 21, 800, c, "start"))
        s.append(t(x + 72, y + 60, tool, 13.5, 600, "#5b6675", "start"))
        s.append(rect(x + 16, y + 92, w - 32, 46, "#f5f7fb", "#e2e7ef", r=8, sw=1))
        s.append(t(x + w / 2, y + 120, ex, 13, 400, "#1b2430"))
    s.append(svg_arrow(312, 100, 346, 100)); s.append(svg_arrow(652, 100, 686, 100))
    s.append(svg_arrow(840, 182, 840, 226))
    s.append(svg_arrow(688, 310, 654, 310)); s.append(svg_arrow(348, 310, 314, 310))
    s.append(t(160, 420, "step 6: on the website · app.powerbi.com", 12, 600, "#3c8d4a", "middle", True))
    return svg(430, s)


# ---------------------------------------------------------------- 3. star schema + import/DQ
def star_svg():
    s = []
    cx, cy = 500, 170
    dims = [("📅", "Date", "day, month, year", 120, 60), ("📦", "Product", "name, category, price", 880, 60),
            ("👤", "Customer", "name, city, segment", 120, 280), ("🏬", "Store", "store, region", 880, 280)]
    for e, name, cols, x, y in dims:
        s.append(f'<line x1="{cx}" y1="{cy}" x2="{x}" y2="{y}" stroke="#7b4fc4" stroke-width="2.5"/>')
    s.append(rect(cx - 150, cy - 85, 300, 170, "#fff6d6", "#c08f00", r=16, sw=3))
    s.append(t(cx, cy - 50, "SALES  (fact table)", 18, 800, "#8a6500"))
    s.append(t(cx, cy - 25, "what happened: the numbers", 13, 400, "#5b6675", italic=True))
    for i, line in enumerate(["DateKey · ProductKey", "CustomerKey · StoreKey", "Quantity · Amount"]):
        s.append(t(cx, cy + 8 + i * 22, line, 14, 500))
    for e, name, cols, x, y in dims:
        s.append(rect(x - 110, y - 48, 220, 96, "#f1e8fb", "#7b4fc4", r=14, sw=2))
        s.append(emo(x - 72, y + 12, e, 30))
        s.append(t(x + 15, y - 6, name, 17, 800, "#5b3a96"))
        s.append(t(x + 15, y + 18, cols, 12, 400, "#5b6675"))
        mx, my = (cx + x) / 2, (cy + y) / 2
        s.append(rect(mx - 22, my - 13, 44, 24, "#fff", "#7b4fc4", r=12, sw=1.5))
        s.append(t(mx, my + 4, "1 → ∗", 11, 700, "#7b4fc4"))
    return svg(345, s)


def import_dq_svg():
    s = []
    for i, (title, sub, col, fill) in enumerate([("IMPORT", "copy the data in (start here)", "#1f6fb2", "#eaf3fc"),
                                                ("DIRECTQUERY", "ask the database live", "#d27300", "#fdf1e2")]):
        x0 = 10 + i * 500
        s.append(rect(x0, 10, 480, 255, fill, col, r=16, sw=2))
        s.append(t(x0 + 240, 42, title, 19, 800, col))
        s.append(t(x0 + 240, 64, sub, 13, 400, "#5b6675", italic=True))
        s.append(emo(x0 + 70, 145, "🗄️", 40)); s.append(t(x0 + 70, 180, "Database", 13, 600))
        s.append(emo(x0 + 240, 145, "📊", 40)); s.append(t(x0 + 240, 180, "Power BI", 13, 600))
        s.append(emo(x0 + 410, 145, "🧑‍💼" if False else "👤", 40)); s.append(t(x0 + 410, 180, "User", 13, 600))
        if i == 0:
            s.append(svg_arrow(x0 + 105, 125, x0 + 200, 125)); s.append(t(x0 + 152, 112, "copy at 7 AM", 11.5, 600, col))
            s.append(svg_arrow(x0 + 280, 125, x0 + 375, 125)); s.append(t(x0 + 327, 112, "instant", 11.5, 600, col))
            s.append(t(x0 + 240, 218, "⚡ Very fast    •    🕖 Data as of the last refresh", 13.5, 600))
            s.append(t(x0 + 240, 242, "Like downloading a movie, then watching it", 12.5, 400, "#5b6675", italic=True))
        else:
            s.append(svg_arrow(x0 + 375, 125, x0 + 280, 125)); s.append(t(x0 + 327, 112, "each click", 11.5, 600, col))
            s.append(svg_arrow(x0 + 200, 125, x0 + 105, 125)); s.append(t(x0 + 152, 112, "live SQL query", 11.5, 600, col))
            s.append(t(x0 + 240, 218, "🔄 Always fresh    •    🐢 Slower", 13.5, 600))
            s.append(t(x0 + 240, 242, "Like streaming a movie online", 12.5, 400, "#5b6675", italic=True))
    return svg(275, s)


# ---------------------------------------------------------------- 4. refresh, sharing, security
def refresh_svg():
    ev = [("🌙", "2:00 AM", "ETL loads new", "data into DB", "#2a9d8f"), ("🔌", "6:55 AM", "Gateway connects", "cloud ↔ office DB", "#7b4fc4"),
          ("🔄", "7:00 AM", "Power BI refresh", "(scheduled)", "#c08f00"), ("☕", "9:00 AM", "Manager opens", "today's report", "#3c8d4a")]
    s = [f'<line x1="60" y1="70" x2="940" y2="70" stroke="#cfd6e2" stroke-width="6" stroke-linecap="round"/>']
    for i, (e, tm, a, b, c) in enumerate(ev):
        x = 125 + i * 250
        s.append(f'<circle cx="{x}" cy="70" r="34" fill="#fff" stroke="{c}" stroke-width="4"/>')
        s.append(emo(x, 82, e, 30))
        s.append(t(x, 132, tm, 17, 800, c))
        s.append(t(x, 155, a, 13.5, 600)); s.append(t(x, 174, b, 13, 400, "#5b6675"))
    return svg(190, s)


def hub_svg():
    s = []
    cx, cy = 500, 165
    spokes = [("📱", "Mobile app", 140, 55), ("💬", "Microsoft Teams", 140, 165), ("📧", "Email subscription", 140, 275),
              ("📦", "Power BI App", 860, 55), ("📗", "Analyze in Excel", 860, 165), ("🔔", "KPI alerts", 860, 275)]
    for e, name, x, y in spokes:
        s.append(f'<line x1="{cx}" y1="{cy}" x2="{x}" y2="{y}" stroke="#d27300" stroke-width="2" stroke-dasharray="6 5"/>')
    s.append(rect(cx - 160, cy - 70, 320, 140, "#fde9cc", "#d27300", r=18, sw=3))
    s.append(emo(cx, cy - 15, "☁️", 40))
    s.append(t(cx, cy + 25, "Power BI Service", 19, 800, "#a35a00"))
    s.append(t(cx, cy + 48, "app.powerbi.com", 13, 400, "#5b6675"))
    for e, name, x, y in spokes:
        s.append(rect(x - 125, y - 30, 250, 60, "#fff", "#d27300", r=30, sw=2))
        s.append(emo(x - 88, y + 10, e, 26))
        s.append(t(x + 15, y + 6, name, 15, 700))
    return svg(320, s)


def rls_svg():
    s = []
    s.append(rect(10, 60, 230, 140, "#fff6d6", "#c08f00", r=16, sw=2.5))
    s.append(emo(125, 115, "📊", 36)); s.append(t(125, 150, "ONE report", 17, 800, "#8a6500"))
    s.append(t(125, 172, "all regions inside", 13, 400, "#5b6675"))
    s.append(rect(290, 105, 160, 50, "#9b1c31", "#9b1c31", r=25))
    s.append(t(370, 136, "🔒 Security", 15, 700, "#fff"))
    s.append(svg_arrow(242, 130, 286, 130))
    users = [("👤", "North manager", "sees North rows only", 20), ("👤", "South manager", "sees South rows only", 100), ("👑", "CEO", "sees everything", 180)]
    for e, who, what, y in users:
        s.append(svg_arrow(452, 130, 540, y + 30))
        s.append(rect(545, y, 445, 60, "#fdecef", "#9b1c31", r=12, sw=1.5))
        s.append(emo(585, y + 41, e, 28))
        s.append(t(620, y + 27, who, 15, 700, "#1b2430", "start"))
        s.append(t(620, y + 48, what, 13, 400, "#5b6675", "start"))
    return svg(250, s)


# ---------------------------------------------------------------- 5. role
def role_svg():
    s = []
    people = [("👷", "Data Engineer", "#2a9d8f", "#e3f4f0", ["Builds ETL pipelines (ADF)", "Cleans + loads data", "Owns the database"]),
              ("🧑‍💻", "YOU · Power BI Developer", "#c08f00", "#fff6d6", ["Understands the business need", "Builds model + DAX + visuals", "Publishes, refreshes, secures"]),
              ("👔", "Business User", "#3c8d4a", "#e6f5e8", ["Reads the dashboard", "Makes decisions", "Asks new questions"])]
    for i, (e, name, c, f, items) in enumerate(people):
        x = 10 + i * 345
        s.append(rect(x, 20, 290, 230, f, c, r=18, sw=4 if i == 1 else 2))
        s.append(emo(x + 145, 82, e, 46))
        s.append(t(x + 145, 120, name, 17 if i != 1 else 16, 800, c))
        for j, it in enumerate(items):
            s.append(t(x + 30, 158 + j * 28, "✓", 15, 800, c, "start"))
            s.append(t(x + 52, 158 + j * 28, it, 13.5, 400, "#1b2430", "start"))
    s.append(svg_arrow(303, 135, 351, 135)); s.append(t(327, 122, "data", 12, 700, "#5b6675"))
    s.append(svg_arrow(648, 135, 696, 135)); s.append(t(672, 122, "report", 12, 700, "#5b6675"))
    s.append('<path d="M 845 254 C 845 300, 500 300, 500 258" fill="none" stroke="#3c8d4a" stroke-width="2.2" stroke-dasharray="7 5" marker-end="url(#ah)"/>')
    s.append(t(670, 302, "↺ new request: \"Can I also see profit by region?\"", 13, 600, "#3c8d4a"))
    return svg(315, s)


def journey_svg():
    steps = [("Ask", "user's need"), ("Understand", "which KPIs?"), ("Sketch", "draw layout"),
             ("Build", "model + visuals"), ("Test", "numbers match?"), ("Publish", "share + refresh")]
    cols = ["#1f6fb2", "#1f6fb2", "#2a9d8f", "#c08f00", "#9b1c31", "#3c8d4a"]
    s = []
    w, h = 170, 80
    for i, (a, b) in enumerate(steps):
        x, y = 5 + i * 165, 10
        pts = f"{x},{y} {x+w-20},{y} {x+w},{y+h/2} {x+w-20},{y+h} {x},{y+h} {x+20},{y+h/2}"
        s.append(f'<polygon points="{pts}" fill="{cols[i]}"/>')
        s.append(t(x + w / 2 + 2, y + 36, f"{i+1}. {a}", 15, 800, "#fff"))
        s.append(t(x + w / 2 + 2, y + 58, b, 11.5, 400, "#eef4fb"))
    return svg(100, s)


# ---------------------------------------------------------------- 6. skills
def stairs_svg():
    steps = [("ADF basics", "✓ you have this", "#3c8d4a"), ("SQL", "query the DB", "#1f6fb2"), ("Data modeling", "star schema", "#7b4fc4"),
             ("Power Query", "clean data", "#2a9d8f"), ("DAX", "KPIs + measures", "#c08f00"), ("Visuals", "tell the story", "#d27300"),
             ("Service + Security", "share safely", "#9b1c31")]
    s = []
    w, hstep, base = 138, 30, 320
    for i, (name, sub, c) in enumerate(steps):
        x = 8 + i * (w + 4)
        top = base - (i + 1) * hstep - 40
        s.append(rect(x, top, w, base - top, c, c, r=8, sw=0))
        s.append(t(x + w / 2, top + 26, name, 14.5 if len(name) < 14 else 12.5, 800, "#fff"))
        s.append(t(x + w / 2, top + 46, sub, 11.5, 400, "#f3f6fb"))
        s.append(t(x + w / 2, base - 8, f"Step {i}", 11, 700, "#ffffffcc"))
    s.append(t(77, 238, "📍 YOU ARE HERE", 13, 800, "#3c8d4a"))
    s.append(t(985, 52, "🎯 Job-ready Power BI Developer", 16, 800, "#0f3d6e", "end"))
    return svg(325, s)


# ---------------------------------------------------------------- build
def build():
    b = []
    b.append(sec("1", "The whole story in one picture",
        '<p class="lead">Every company follows the same 5 steps to turn raw data into decisions. <b>As a Power BI developer, your work starts at step 4</b>: the data is already clean and waiting in a database.</p>'
        + figure(big_picture_svg(), "Raw data → cleaned → stored → turned into reports → used for decisions")
        + cards([("You do NOT need to…", "<p>Build the pipelines or fix the source systems. That is the data engineer's job.</p>", "#9b1c31"),
                 ("You DO need to…", "<p>Take clean data from the database and turn it into reports that answer business questions.</p>", "#1e7b46"),
                 ("Your knowledge of ADF helps", "<p>You understand where the data comes from and when it arrives.</p>", "#1f6fb2")])))

    b.append(sec("2", "What you do inside Power BI: 6 simple steps",
        '<p class="lead">You build on your laptop in <b>Power BI Desktop</b>, then share on the website, the <b>Power BI Service</b>.</p>'
        + figure(inside_pbi_svg(), "The Power BI developer's daily workflow")
        + tbl(["Word", "Simple meaning"], [
            ["<b>Power Query</b>", "The cleaning tool inside Power BI (like Excel's \"tidy up\" steps, but repeatable)"],
            ["<b>Model</b>", "How your tables are linked together"],
            ["<b>DAX</b>", "Formulas for numbers like Total Sales or Growth % (like Excel formulas, but smarter)"],
            ["<b>Report / Dashboard</b>", "The pages of charts users look at"],
            ["<b>Refresh</b>", "Power BI re-reading the database so numbers stay up to date"]]), brk=True))

    b.append(sec("3", "How Power BI takes data from the database",
        "<h3>Two ways to connect</h3>" + figure(import_dq_svg(), "Beginners: always start with Import. Use DirectQuery only when data must be live.")
        + "<h3>How the tables should look: the star schema</h3>"
        + figure(star_svg(), "One fact table in the middle (numbers), describing tables around it (who, what, when, where)")
        + callout("tip", "Easy rule to remember",
                  "<p><b>Fact</b> = something that happened (a sale, with its amount). <b>Dimension</b> = describes it: <b>when</b> (Date), <b>what</b> (Product), <b>who</b> (Customer), <b>where</b> (Store). "
                  "One dimension row links to many fact rows (1 → ∗).</p>"), brk=True))

    b.append(sec("4", "How business users get the report",
        "<h3>Every morning: fresh data without anyone doing anything</h3>" + figure(refresh_svg(), "Scheduled refresh keeps reports up to date automatically")
        + "<h3>Where people see it</h3>" + figure(hub_svg(), "You publish once; people open it wherever they work")
        + "<h3>Everyone sees only their own data</h3>" + figure(rls_svg(), "Row-Level Security (RLS): one report, different data per person"), brk=True))

    b.append(sec("5", "Your role, clearly",
        figure(role_svg(), "Where you sit between the data team and the business")
        + "<h3>How one request becomes a dashboard</h3>" + figure(journey_svg(), "The 6-step journey of every dashboard request")
        + cards([("Example request", "<p><i>\"I want to see monthly sales by region, compared with last year.\"</i></p>", "#1f6fb2"),
                 ("What you build", "<p>Connect to Sales views → link Date/Region → DAX: Sales, Sales LY, Growth % → line chart + bar chart + region slicer.</p>", "#c08f00"),
                 ("Value you create", "<p>The manager stops waiting days for an Excel file. They see it every morning and act faster.</p>", "#1e7b46")]), brk=True))

    b.append(sec("6", "Your path from here",
        figure(stairs_svg(), "Climb one step at a time. Each step is a hands-on POC in Document 3.")
        + "<div class='cards' style='--cols:2'>"
        + "<div class='card' style='--c:#1e7b46'><h4>Is this role a good fit for you?</h4><p><b>Yes.</b> You already know where data comes from (ADF). "
          "Focus on <b>SQL → data modeling → DAX</b>, because interviews test these the most.</p></div>"
        + "<div class='card' style='--c:#c08f00'><h4>Indicative pay in India (check current job sites)</h4>"
          "<p>0–2 yrs: ₹3–6 LPA · 2–5 yrs: ₹6–12 LPA<br>5–8 yrs: ₹12–20 LPA · Lead: ₹20–35+ LPA</p></div></div>"
        + "<h3>Practise it all on your own laptop</h3>" + figure(local_svg(), "Your free local lab. Step-by-step setup is in Document 3."), brk=True))

    cov = cover("Power BI Developer Guide · Document 1 of 3 · Beginner edition",
                "How Data Becomes<br>a Dashboard",
                "A picture-first guide: from raw data to the business user, and exactly where the Power BI developer fits.",
                ["The big picture", "6 steps inside Power BI", "Import vs DirectQuery", "Star schema", "Sharing + security", "Your role + path"],
                "Hands-on learning portfolio · <b>Edition: December 2026</b>")
    return page("How Data Becomes a Dashboard", "Power BI Developer Guide · Beginner Architecture", cov, "".join(b))
