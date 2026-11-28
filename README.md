# CleanLib - Modern Library Management System

A lightweight, modern, and production-ready Library Management System built with Python, Flask, SQLite, and Tailwind CSS.

## Features

- **Inventory Management**: Add, search, filter, and delete books with automated stock tracking.
- **Member Directory**: Track membership profiles, contact info, and active loans.
- **Circulation & Lending**: Seamless checkout and return workflows with real-time stock balance.
- **Overdue Tracking & Metrics**: Real-time dashboard showing active loans, overdue items, inventory counts, and member totals.
- **Clean Modular Architecture**: Clean separation of database logic, service layer, web presentation, and tests.

## Project Structure

```text
├── app/
│   ├── __init__.py      # Flask application factory
│   ├── database.py      # SQLite connection & schema initialization
│   ├── services.py      # Core business logic (Books, Members, Loans)
│   ├── routes.py        # Web routes and API endpoints
│   ├── templates/       # HTML5 + Tailwind CSS templates
│   │   ├── base.html
│   │   ├── index.html
│   │   ├── members.html
│   │   └── loans.html
│   └── static/
│       ├── css/style.css
│       └── js/app.js
├── tests/
│   └── test_main.py     # Automated test suite (CRUD, lending, inventory rules)
├── main.py              # Application entry point with mock seeder
├── requirements.txt     # Python dependencies
└── README.md
```

## Quick Start

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Run the Application**:
   ```bash
   python main.py
   ```
   The application will automatically initialize the database, seed starter sample data if empty, and start the local server at `http://127.0.0.1:5000`.

3. **Run Tests**:
   ```bash
   pytest
   ```
