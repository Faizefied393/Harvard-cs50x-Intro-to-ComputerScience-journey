# CS50 Journey Hub

A personal progress tracker for CS50x students — built as a CS50x final project.

## Problem it Solves

CS50 spans 10 weeks of dense content. It's easy to lose track of what you've learned, forget key concepts, or not have a place to reflect. CS50 Journey Hub gives every student a private, organized space to track their progress week by week, take notes, save resources, and look back on how far they've come.

## Features

- **User accounts** — register, login, logout with hashed passwords
- **10-week dashboard** — auto-created on registration, visual status badges, progress bar, and a bar chart
- **Per-week pages** — update status (Not Started / In Progress / Complete), write reflections, and check off key concepts
- **Notes** — add, edit, delete notes per week with optional tags; filter by tag; favorite notes
- **Resources** — save labeled links per week; remove when done
- **Favorites** — star any note; view all favorites in one place
- **Search** — full-text search across all notes by title, content, or tag; browse by tag cloud
- **Export** — download your full journal as a plain-text file
- **Dark/light mode** — toggle persisted in localStorage
- **Concept checklists** — per-week concept lists with checkbox state saved locally

## Tech Stack

- **Python / Flask** — backend routing, sessions, form handling
- **SQLite via cs50 library** — database
- **Jinja2** — HTML templating
- **Vanilla JS** — dark mode, Chart.js integration, localStorage for concept checks
- **Chart.js** — week status bar chart on dashboard

## Folder Structure

```
cs50-journey-hub/
├── app.py              # All Flask routes
├── schema.sql          # Database schema
├── project.db          # SQLite database (created on setup)
├── requirements.txt
├── README.md
├── static/
│   ├── styles.css
│   └── script.js
└── templates/
    ├── layout.html
    ├── index.html
    ├── login.html
    ├── register.html
    ├── dashboard.html
    ├── week.html
    ├── add_note.html
    ├── edit_note.html
    ├── search.html
    └── favorites.html
```

## Database Schema

**users** — id, username, hash  
**weeks** — id, user_id, week_number, title, status, reflection  
**notes** — id, user_id, week_id, title, content, tag, favorite, created_at  
**resources** — id, user_id, week_id, label, url

## How to Run

```bash
# 1. Clone / enter the project folder
cd cs50-journey-hub

# 2. Create and activate a virtual environment
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # Mac/Linux

# 3. Install dependencies
pip install flask flask-session cs50 werkzeug

# 4. Initialize the database
sqlite3 project.db ".read schema.sql"

# 5. Run the app
flask run
```

Then open: http://127.0.0.1:5000

## Future Improvements

- Email/password reset
- Markdown support in notes
- Per-week progress percentage based on concept checklist completion
- Mobile-optimized layout
- Shared public profiles
- Due date reminders for problem sets
