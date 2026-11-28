from flask import Blueprint, current_app, render_template, request, redirect, url_for, flash
from app.services import LibraryService

library_bp = Blueprint("library", __name__)

def get_service() -> LibraryService:
    return LibraryService(current_app.config["DATABASE"])

@library_bp.route("/")
def index():
    service = get_service()
    search = request.args.get("search", "").strip()
    genre = request.args.get("genre", "all").strip()
    books = service.get_books(search=search if search else None, genre=genre)
    stats = service.get_dashboard_stats()
    members = service.get_members()
    genres = ["Fiction", "Non-Fiction", "Science", "Technology", "History", "Philosophy"]
    return render_template("index.html", books=books, stats=stats, members=members, genres=genres, search=search, selected_genre=genre)

@library_bp.route("/books/add", methods=["POST"])
def add_book():
    service = get_service()
    title = request.form.get("title")
    author = request.form.get("author")
    isbn = request.form.get("isbn")
    genre = request.form.get("genre")
    copies = request.form.get("total_copies", type=int)

    if not all([title, author, isbn, genre, copies]):
        flash("Please fill in all book fields properly.", "error")
        return redirect(url_for("library.index"))

    try:
        service.add_book(title, author, isbn, genre, copies)
        flash(f"Book '{title}' added successfully!", "success")
    except Exception as e:
        flash(f"Failed to add book: {str(e)}", "error")

    return redirect(url_for("library.index"))

@library_bp.route("/books/<int:book_id>/delete", methods=["POST"])
def delete_book(book_id: int):
    service = get_service()
    try:
        service.delete_book(book_id)
        flash("Book deleted successfully.", "success")
    except Exception as e:
        flash(str(e), "error")
    return redirect(url_for("library.index"))

@library_bp.route("/members")
def members():
    service = get_service()
    member_list = service.get_members()
    return render_template("members.html", members=member_list)

@library_bp.route("/members/add", methods=["POST"])
def add_member():
    service = get_service()
    name = request.form.get("name")
    email = request.form.get("email")
    phone = request.form.get("phone")

    if not all([name, email, phone]):
        flash("Please complete all member fields.", "error")
        return redirect(url_for("library.members"))

    try:
        service.add_member(name, email, phone)
        flash(f"Member '{name}' registered successfully!", "success")
    except Exception as e:
        flash(f"Failed to register member: {str(e)}", "error")

    return redirect(url_for("library.members"))

@library_bp.route("/loans")
def loans():
    service = get_service()
    filter_type = request.args.get("filter", "all")
    all_loans = service.get_loans(filter_type=filter_type)
    return render_template("loans.html", loans=all_loans, active_filter=filter_type)

@library_bp.route("/loans/borrow", methods=["POST"])
def borrow():
    service = get_service()
    book_id = request.form.get("book_id", type=int)
    member_id = request.form.get("member_id", type=int)
    days = request.form.get("days", default=14, type=int)

    try:
        service.borrow_book(book_id, member_id, days=days)
        flash("Book checked out successfully!", "success")
    except Exception as e:
        flash(str(e), "error")
    return redirect(url_for("library.index"))

@library_bp.route("/loans/<int:loan_id>/return", methods=["POST"])
def return_book(loan_id: int):
    service = get_service()
    try:
        service.return_book(loan_id)
        flash("Book returned and restocked!", "success")
    except Exception as e:
        flash(str(e), "error")
    return redirect(url_for("library.loans"))
