import pytest
import os
from app import create_app
from app.services import LibraryService

@pytest.fixture
def temp_db(tmp_path):
    db_file = str(tmp_path / "test_library.db")
    return db_file

@pytest.fixture
def service(temp_db):
    from app.database import init_db
    init_db(temp_db)
    return LibraryService(temp_db)

@pytest.fixture
def client(temp_db):
    app = create_app(db_path=temp_db)
    app.config["TESTING"] = True
    with app.test_client() as test_client:
        yield test_client

def test_book_crud_and_stock(service):
    book_id = service.add_book("Pragmatic Programmer", "David Thomas", "978-0135957059", "Technology", 2)
    book = service.get_book(book_id)
    assert book["title"] == "Pragmatic Programmer"
    assert book["total_copies"] == 2
    assert book["available_copies"] == 2

    # Check search
    results = service.get_books(search="Pragmatic")
    assert len(results) == 1
    assert results[0]["id"] == book_id

def test_borrow_and_return_lifecycle(service):
    b_id = service.add_book("Refactoring", "Martin Fowler", "978-0201485677", "Technology", 1)
    m_id = service.add_member("John Doe", "john@example.com", "1234567890")

    # Borrow book
    loan_id = service.borrow_book(b_id, m_id, days=7)
    assert loan_id > 0

    # Copies should decrement to 0
    book_after = service.get_book(b_id)
    assert book_after["available_copies"] == 0

    # Borrowing again should raise ValueError
    with pytest.raises(ValueError, match="No copies available"):
        service.borrow_book(b_id, m_id)

    # Return book
    service.return_book(loan_id)
    book_returned = service.get_book(b_id)
    assert book_returned["available_copies"] == 1

    # Returning an already returned loan should fail
    with pytest.raises(ValueError, match="already been returned"):
        service.return_book(loan_id)

def test_delete_book_guard(service):
    b_id = service.add_book("Test Book", "Author", "ISBN001", "Fiction", 1)
    m_id = service.add_member("Jane", "jane@example.com", "999888777")
    service.borrow_book(b_id, m_id)

    # Deleting actively borrowed book should fail
    with pytest.raises(ValueError, match="Cannot delete book while copies are actively borrowed"):
        service.delete_book(b_id)

def test_web_routes(client):
    # Home catalog check
    response = client.get("/")
    assert response.status_code == 200
    assert b"CleanLib" in response.data

    # Add member via HTTP
    resp_member = client.post("/members/add", data={
        "name": "Test User",
        "email": "test@test.com",
        "phone": "555-1111"
    }, follow_redirects=True)
    assert resp_member.status_code == 200
    assert b"Test User" in resp_member.data

    # Add book via HTTP
    resp_book = client.post("/books/add", data={
        "title": "HTTP Test Book",
        "author": "Tester",
        "isbn": "999-123",
        "genre": "Science",
        "total_copies": 3
    }, follow_redirects=True)
    assert resp_book.status_code == 200
    assert b"HTTP Test Book" in resp_book.data
