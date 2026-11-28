from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
from app.database import get_db

class LibraryService:
    def __init__(self, db_path: str):
        self.db_path = db_path

    # ---------------- BOOKS ----------------
    def get_books(self, search: Optional[str] = None, genre: Optional[str] = None) -> List[Dict[str, Any]]:
        query = "SELECT * FROM books WHERE 1=1"
        params: List[Any] = []

        if search:
            query += " AND (title LIKE ? OR author LIKE ? OR isbn LIKE ?)"
            term = f"%{search.strip()}%"
            params.extend([term, term, term])
        if genre and genre != "all":
            query += " AND genre = ?"
            params.append(genre)

        query += " ORDER BY id DESC"
        with get_db(self.db_path) as conn:
            rows = conn.execute(query, params).fetchall()
            return [dict(row) for row in rows]

    def get_book(self, book_id: int) -> Optional[Dict[str, Any]]:
        with get_db(self.db_path) as conn:
            row = conn.execute("SELECT * FROM books WHERE id = ?", (book_id,)).fetchone()
            return dict(row) if row else None

    def add_book(self, title: str, author: str, isbn: str, genre: str, copies: int) -> int:
        with get_db(self.db_path) as conn:
            cursor = conn.execute(
                "INSERT INTO books (title, author, isbn, genre, total_copies, available_copies) VALUES (?, ?, ?, ?, ?, ?)",
                (title.strip(), author.strip(), isbn.strip(), genre.strip(), copies, copies)
            )
            return cursor.lastrowid

    def delete_book(self, book_id: int) -> bool:
        with get_db(self.db_path) as conn:
            # Prevent deletion if active loans exist
            active_loans = conn.execute(
                "SELECT COUNT(*) as count FROM loans WHERE book_id = ? AND returned_at IS NULL",
                (book_id,)
            ).fetchone()["count"]
            if active_loans > 0:
                raise ValueError("Cannot delete book while copies are actively borrowed.")
            cursor = conn.execute("DELETE FROM books WHERE id = ?", (book_id,))
            return cursor.rowcount > 0

    # ---------------- MEMBERS ----------------
    def get_members(self) -> List[Dict[str, Any]]:
        query = """
        SELECT m.*, 
            (SELECT COUNT(*) FROM loans l WHERE l.member_id = m.id AND l.returned_at IS NULL) as active_loans
        FROM members m
        ORDER BY m.id DESC
        """
        with get_db(self.db_path) as conn:
            rows = conn.execute(query).fetchall()
            return [dict(row) for row in rows]

    def add_member(self, name: str, email: str, phone: str) -> int:
        with get_db(self.db_path) as conn:
            cursor = conn.execute(
                "INSERT INTO members (name, email, phone) VALUES (?, ?, ?)",
                (name.strip(), email.strip().lower(), phone.strip())
            )
            return cursor.lastrowid

    # ---------------- LOANS ----------------
    def borrow_book(self, book_id: int, member_id: int, days: int = 14) -> int:
        with get_db(self.db_path) as conn:
            book = conn.execute("SELECT available_copies FROM books WHERE id = ?", (book_id,)).fetchone()
            if not book:
                raise ValueError("Book not found.")
            if book["available_copies"] <= 0:
                raise ValueError("No copies available for borrowing.")

            member = conn.execute("SELECT status FROM members WHERE id = ?", (member_id,)).fetchone()
            if not member:
                raise ValueError("Member not found.")
            if member["status"] != "active":
                raise ValueError("Member is inactive and cannot borrow books.")

            due_date = (datetime.utcnow() + timedelta(days=days)).strftime("%Y-%m-%d")
            cursor = conn.execute(
                "INSERT INTO loans (book_id, member_id, due_date) VALUES (?, ?, ?)",
                (book_id, member_id, due_date)
            )
            conn.execute(
                "UPDATE books SET available_copies = available_copies - 1 WHERE id = ?",
                (book_id,)
            )
            return cursor.lastrowid

    def return_book(self, loan_id: int) -> None:
        with get_db(self.db_path) as conn:
            loan = conn.execute("SELECT * FROM loans WHERE id = ?", (loan_id,)).fetchone()
            if not loan:
                raise ValueError("Loan record not found.")
            if loan["returned_at"] is not None:
                raise ValueError("Book has already been returned.")

            now = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")
            conn.execute("UPDATE loans SET returned_at = ? WHERE id = ?", (now, loan_id))
            conn.execute(
                "UPDATE books SET available_copies = available_copies + 1 WHERE id = ?",
                (loan["book_id"],)
            )

    def get_loans(self, filter_type: str = "all") -> List[Dict[str, Any]]:
        query = """
        SELECT l.id, l.book_id, l.member_id, l.borrowed_at, l.due_date, l.returned_at,
               b.title as book_title, b.isbn,
               m.name as member_name, m.email as member_email,
               DATE('now') > DATE(l.due_date) AND l.returned_at IS NULL as is_overdue
        FROM loans l
        JOIN books b ON l.book_id = b.id
        JOIN members m ON l.member_id = m.id
        """
        if filter_type == "active":
            query += " WHERE l.returned_at IS NULL"
        elif filter_type == "overdue":
            query += " WHERE l.returned_at IS NULL AND DATE('now') > DATE(l.due_date)"
        elif filter_type == "returned":
            query += " WHERE l.returned_at IS NOT NULL"

        query += " ORDER BY l.id DESC"
        with get_db(self.db_path) as conn:
            rows = conn.execute(query).fetchall()
            return [dict(row) for row in rows]

    # ---------------- METRICS ----------------
    def get_dashboard_stats(self) -> Dict[str, int]:
        with get_db(self.db_path) as conn:
            total_books = conn.execute("SELECT COUNT(*) as c FROM books").fetchone()["c"]
            total_copies = conn.execute("SELECT COALESCE(SUM(total_copies), 0) as c FROM books").fetchone()["c"]
            active_loans = conn.execute("SELECT COUNT(*) as c FROM loans WHERE returned_at IS NULL").fetchone()["c"]
            overdue = conn.execute(
                "SELECT COUNT(*) as c FROM loans WHERE returned_at IS NULL AND DATE('now') > DATE(due_date)"
            ).fetchone()["c"]
            total_members = conn.execute("SELECT COUNT(*) as c FROM members").fetchone()["c"]

            return {
                "total_titles": total_books,
                "total_copies": total_copies,
                "active_loans": active_loans,
                "overdue_loans": overdue,
                "total_members": total_members
            }
