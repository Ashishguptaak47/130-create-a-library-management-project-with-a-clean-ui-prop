import os
from app import create_app
from app.services import LibraryService

def seed_demo_data(db_path: str) -> None:
    service = LibraryService(db_path)
    # Seed initial catalog if empty
    if len(service.get_books()) == 0:
        b1 = service.add_book("Designing Data-Intensive Applications", "Martin Kleppmann", "978-1449373320", "Technology", 3)
        b2 = service.add_book("Clean Code", "Robert C. Martin", "978-0132350884", "Technology", 2)
        b3 = service.add_book("Sapiens: A Brief History of Humankind", "Yuval Noah Harari", "978-0062316097", "History", 4)
        b4 = service.add_book("Dune", "Frank Herbert", "978-0441172719", "Fiction", 2)

        m1 = service.add_member("Alice Johnson", "alice@example.com", "+1-555-0101")
        m2 = service.add_member("Bob Vance", "bob@example.com", "+1-555-0102")

        # Add a sample loan
        service.borrow_book(b1, m1, days=14)

def main():
    db_path = os.environ.get("LIBRARY_DB_PATH", "library.db")
    app = create_app(db_path=db_path)
    seed_demo_data(db_path)
    print("Starting CleanLib Management Server on http://127.0.0.1:5000")
    app.run(host="0.0.0.0", port=5000, debug=True)

if __name__ == "__main__":
    main()
