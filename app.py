from cs50 import SQL
from flask import Flask, flash, redirect, render_template, request, session, jsonify
from flask_session import Session
from werkzeug.security import check_password_hash, generate_password_hash
from functools import wraps

app = Flask(__name__)
app.config["SESSION_PERMANENT"] = False
app.config["SESSION_TYPE"] = "filesystem"
Session(app)

db = SQL("sqlite:///project.db")

WEEK_TITLES = {
    0: "Scratch",
    1: "C",
    2: "Arrays",
    3: "Algorithms",
    4: "Memory",
    5: "Data Structures",
    6: "Python",
    7: "SQL",
    8: "HTML, CSS, JavaScript",
    9: "Flask"
}

WEEK_CONCEPTS = {
    0: ["Sprites & costumes", "Loops", "Conditionals", "Events", "Variables", "Functions"],
    1: ["Data types", "Variables", "Loops", "Functions", "Conditionals", "Compilation"],
    2: ["Arrays", "Strings", "Command-line args", "Cryptography basics"],
    3: ["Linear search", "Binary search", "Bubble sort", "Selection sort", "Merge sort", "Big O notation"],
    4: ["Pointers", "Memory allocation", "malloc/free", "Valgrind", "File I/O"],
    5: ["Linked lists", "Stacks", "Queues", "Hash tables", "Tries", "Trees"],
    6: ["Python syntax", "Python I/O", "Exceptions", "Libraries", "OOP basics"],
    7: ["SQL basics", "SELECT/INSERT/UPDATE/DELETE", "Joins", "Indexes", "SQLite"],
    8: ["HTML structure", "CSS styling", "DOM", "JavaScript events", "Fetch API"],
    9: ["Flask routes", "Templates/Jinja2", "Sessions", "Forms", "REST APIs"]
}


def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if session.get("user_id") is None:
            return redirect("/login")
        return f(*args, **kwargs)
    return decorated_function


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        confirmation = request.form.get("confirmation")

        if not username or not password or not confirmation:
            flash("Fill in all fields.")
            return redirect("/register")

        if password != confirmation:
            flash("Passwords do not match.")
            return redirect("/register")

        existing = db.execute("SELECT * FROM users WHERE username = ?", username)
        if existing:
            flash("Username already exists.")
            return redirect("/register")

        hash_pw = generate_password_hash(password)
        user_id = db.execute(
            "INSERT INTO users (username, hash) VALUES (?, ?)",
            username, hash_pw
        )

        for week_number, title in WEEK_TITLES.items():
            db.execute(
                "INSERT INTO weeks (user_id, week_number, title) VALUES (?, ?, ?)",
                user_id, week_number, title
            )

        session["user_id"] = user_id
        session["username"] = username
        flash(f"Welcome, {username}! Your journey starts now.")
        return redirect("/dashboard")

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    session.clear()

    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")

        rows = db.execute("SELECT * FROM users WHERE username = ?", username)
        if len(rows) != 1 or not check_password_hash(rows[0]["hash"], password):
            flash("Invalid username or password.")
            return redirect("/login")

        session["user_id"] = rows[0]["id"]
        session["username"] = rows[0]["username"]
        return redirect("/dashboard")

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")


@app.route("/dashboard")
@login_required
def dashboard():
    weeks = db.execute(
        "SELECT * FROM weeks WHERE user_id = ? ORDER BY week_number",
        session["user_id"]
    )
    notes_count = db.execute(
        "SELECT COUNT(*) AS total FROM notes WHERE user_id = ?",
        session["user_id"]
    )[0]["total"]

    completed = db.execute(
        "SELECT COUNT(*) AS total FROM weeks WHERE user_id = ? AND status = 'Complete'",
        session["user_id"]
    )[0]["total"]

    in_progress = db.execute(
        "SELECT COUNT(*) AS total FROM weeks WHERE user_id = ? AND status = 'In Progress'",
        session["user_id"]
    )[0]["total"]

    favorites_count = db.execute(
        "SELECT COUNT(*) AS total FROM notes WHERE user_id = ? AND favorite = 1",
        session["user_id"]
    )[0]["total"]

    recent_notes = db.execute(
        "SELECT notes.*, weeks.week_number, weeks.title AS week_title "
        "FROM notes JOIN weeks ON notes.week_id = weeks.id "
        "WHERE notes.user_id = ? ORDER BY notes.created_at DESC LIMIT 5",
        session["user_id"]
    )

    progress_pct = round((completed / 10) * 100)

    return render_template(
        "dashboard.html",
        weeks=weeks,
        notes_count=notes_count,
        completed=completed,
        in_progress=in_progress,
        favorites_count=favorites_count,
        recent_notes=recent_notes,
        progress_pct=progress_pct,
        username=session.get("username", "")
    )


@app.route("/week/<int:week_number>", methods=["GET", "POST"])
@login_required
def week(week_number):
    week_data = db.execute(
        "SELECT * FROM weeks WHERE user_id = ? AND week_number = ?",
        session["user_id"], week_number
    )

    if not week_data:
        flash("Week not found.")
        return redirect("/dashboard")

    week_data = week_data[0]

    if request.method == "POST":
        action = request.form.get("action")

        if action == "update_week":
            status = request.form.get("status")
            reflection = request.form.get("reflection")
            db.execute(
                "UPDATE weeks SET status = ?, reflection = ? WHERE id = ?",
                status, reflection, week_data["id"]
            )
            flash("Week updated.")

        elif action == "add_resource":
            label = request.form.get("label")
            url = request.form.get("url")
            if label and url:
                db.execute(
                    "INSERT INTO resources (user_id, week_id, label, url) VALUES (?, ?, ?, ?)",
                    session["user_id"], week_data["id"], label, url
                )
                flash("Resource added.")

        return redirect(f"/week/{week_number}")

    tag_filter = request.args.get("tag", "")

    if tag_filter:
        notes = db.execute(
            "SELECT * FROM notes WHERE user_id = ? AND week_id = ? AND tag = ? ORDER BY created_at DESC",
            session["user_id"], week_data["id"], tag_filter
        )
    else:
        notes = db.execute(
            "SELECT * FROM notes WHERE user_id = ? AND week_id = ? ORDER BY created_at DESC",
            session["user_id"], week_data["id"]
        )

    resources = db.execute(
        "SELECT * FROM resources WHERE user_id = ? AND week_id = ?",
        session["user_id"], week_data["id"]
    )

    all_tags = db.execute(
        "SELECT DISTINCT tag FROM notes WHERE user_id = ? AND week_id = ? AND tag != ''",
        session["user_id"], week_data["id"]
    )

    concepts = WEEK_CONCEPTS.get(week_number, [])

    prev_week = week_number - 1 if week_number > 0 else None
    next_week = week_number + 1 if week_number < 9 else None

    return render_template(
        "week.html",
        week=week_data,
        notes=notes,
        resources=resources,
        all_tags=all_tags,
        tag_filter=tag_filter,
        concepts=concepts,
        prev_week=prev_week,
        next_week=next_week
    )


@app.route("/delete_resource/<int:resource_id>", methods=["POST"])
@login_required
def delete_resource(resource_id):
    row = db.execute(
        "SELECT resources.*, weeks.week_number FROM resources JOIN weeks ON resources.week_id = weeks.id "
        "WHERE resources.id = ? AND resources.user_id = ?",
        resource_id, session["user_id"]
    )
    if row:
        week_number = row[0]["week_number"]
        db.execute("DELETE FROM resources WHERE id = ?", resource_id)
    return redirect(f"/week/{week_number}")


@app.route("/add_note/<int:week_number>", methods=["GET", "POST"])
@login_required
def add_note(week_number):
    week_data = db.execute(
        "SELECT * FROM weeks WHERE user_id = ? AND week_number = ?",
        session["user_id"], week_number
    )

    if not week_data:
        flash("Week not found.")
        return redirect("/dashboard")

    week_data = week_data[0]

    if request.method == "POST":
        title = request.form.get("title")
        content = request.form.get("content")
        tag = request.form.get("tag")

        if not title or not content:
            flash("Title and content required.")
            return redirect(f"/add_note/{week_number}")

        db.execute(
            "INSERT INTO notes (user_id, week_id, title, content, tag) VALUES (?, ?, ?, ?, ?)",
            session["user_id"], week_data["id"], title, content, tag
        )
        flash("Note saved!")
        return redirect(f"/week/{week_number}")

    return render_template("add_note.html", week=week_data)


@app.route("/edit_note/<int:note_id>", methods=["GET", "POST"])
@login_required
def edit_note(note_id):
    rows = db.execute(
        "SELECT notes.*, weeks.week_number FROM notes JOIN weeks ON notes.week_id = weeks.id "
        "WHERE notes.id = ? AND notes.user_id = ?",
        note_id, session["user_id"]
    )

    if not rows:
        flash("Note not found.")
        return redirect("/dashboard")

    note = rows[0]

    if request.method == "POST":
        title = request.form.get("title")
        content = request.form.get("content")
        tag = request.form.get("tag")

        db.execute(
            "UPDATE notes SET title = ?, content = ?, tag = ? WHERE id = ?",
            title, content, tag, note_id
        )
        flash("Note updated.")
        return redirect(f"/week/{note['week_number']}")

    return render_template("edit_note.html", note=note)


@app.route("/delete_note/<int:note_id>", methods=["POST"])
@login_required
def delete_note(note_id):
    rows = db.execute(
        "SELECT notes.*, weeks.week_number FROM notes JOIN weeks ON notes.week_id = weeks.id "
        "WHERE notes.id = ? AND notes.user_id = ?",
        note_id, session["user_id"]
    )
    if rows:
        week_number = rows[0]["week_number"]
        db.execute("DELETE FROM notes WHERE id = ?", note_id)
        flash("Note deleted.")
        return redirect(f"/week/{week_number}")
    return redirect("/dashboard")


@app.route("/toggle_favorite/<int:note_id>", methods=["POST"])
@login_required
def toggle_favorite(note_id):
    rows = db.execute(
        "SELECT * FROM notes WHERE id = ? AND user_id = ?",
        note_id, session["user_id"]
    )
    if rows:
        new_val = 0 if rows[0]["favorite"] else 1
        db.execute("UPDATE notes SET favorite = ? WHERE id = ?", new_val, note_id)
    return redirect(request.referrer or "/dashboard")


@app.route("/favorites")
@login_required
def favorites():
    notes = db.execute(
        "SELECT notes.*, weeks.week_number, weeks.title AS week_title "
        "FROM notes JOIN weeks ON notes.week_id = weeks.id "
        "WHERE notes.user_id = ? AND notes.favorite = 1 ORDER BY notes.created_at DESC",
        session["user_id"]
    )
    return render_template("favorites.html", notes=notes)


@app.route("/search")
@login_required
def search():
    q = request.args.get("q", "").strip()
    tag = request.args.get("tag", "").strip()

    if q:
        results = db.execute(
            "SELECT notes.*, weeks.week_number, weeks.title AS week_title "
            "FROM notes JOIN weeks ON notes.week_id = weeks.id "
            "WHERE notes.user_id = ? AND (notes.title LIKE ? OR notes.content LIKE ? OR notes.tag LIKE ?) "
            "ORDER BY notes.created_at DESC",
            session["user_id"], f"%{q}%", f"%{q}%", f"%{q}%"
        )
    elif tag:
        results = db.execute(
            "SELECT notes.*, weeks.week_number, weeks.title AS week_title "
            "FROM notes JOIN weeks ON notes.week_id = weeks.id "
            "WHERE notes.user_id = ? AND notes.tag = ? ORDER BY notes.created_at DESC",
            session["user_id"], tag
        )
    else:
        results = []

    all_tags = db.execute(
        "SELECT DISTINCT tag FROM notes WHERE user_id = ? AND tag != '' ORDER BY tag",
        session["user_id"]
    )

    return render_template("search.html", results=results, q=q, tag=tag, all_tags=all_tags)


@app.route("/export")
@login_required
def export():
    weeks = db.execute(
        "SELECT * FROM weeks WHERE user_id = ? ORDER BY week_number",
        session["user_id"]
    )
    lines = [f"CS50 Journey Export — {session.get('username', '')}\n", "=" * 50 + "\n\n"]

    for w in weeks:
        lines.append(f"Week {w['week_number']}: {w['title']}\n")
        lines.append(f"Status: {w['status']}\n")
        if w["reflection"]:
            lines.append(f"Reflection: {w['reflection']}\n")

        notes = db.execute(
            "SELECT * FROM notes WHERE user_id = ? AND week_id = ? ORDER BY created_at",
            session["user_id"], w["id"]
        )
        for note in notes:
            lines.append(f"\n  [{note['tag'] or 'note'}] {note['title']}\n")
            lines.append(f"  {note['content']}\n")

        lines.append("\n" + "-" * 40 + "\n\n")

    from flask import Response
    content = "".join(lines)
    return Response(
        content,
        mimetype="text/plain",
        headers={"Content-Disposition": "attachment; filename=cs50-journey.txt"}
    )


if __name__ == "__main__":
    app.run(debug=True)
