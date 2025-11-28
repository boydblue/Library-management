ĥ        print("FAILED TO BORROW")


def return_book_ui(lib: Library):
    print("\n--- RETURN BOOK ---")
    if lib.return_book(input("Book ID: "), input("Borrower ID Number: ")):
        print("BOOK RETURNED")
    else:
        print("WRONG ID OR BOOK NOT BORROWED")


def main_menu():
    lib = Library()
    while True:
        print("\n========== LIBRARY SYSTEM ==========")
        print("1. Add Book")
        print("2. View Books")
        print("3. Search Book")
        print("4. Borrow Book (Requires ID + Limit 3)")
        print("5. Return Book (Must match ID)")
        print("6. Exit")
        op = input("\nSelect Option: ")

        if op == "1": add_book_ui(lib)
        elif op == "2": print_book_table(lib.view_all_books())
        elif op == "3": print_book_table(lib.find_by_title(input("Title: ")))
        elif op == "4": borrow_book_ui(lib)
        elif op == "5": return_book_ui(lib)
        elif op == "6": break
        else: print(" INVALID OPTION")


# RUN PROGRAM
if __name__ == "__main__":
    main_menu()

import json
import os
from datetime import datetime
from typing import Optional, List, Dict

DATA_FILE = "books.json"


class Book:
    """Represents a book record in the library."""
    def __init__(self, book_id: str, title: str, author: str, year_published: int,
                 availability: str = "Available", borrower: Optional[str] = None,
                 date_borrowed: Optional[str] = None):
        self.book_id = book_id
        self.title = title
        self.author = author
        self.year_published = year_published
        self.availability = availability  # "Available" or "Borrowed"
        self.borrower = borrower
        self.date_borrowed = date_borrowed

    def to_dict(self) -> Dict:
        """Convert Book object to a serializable dictionary."""
        return {
            "book_id": self.book_id,
            "title": self.title,
            "author": self.author,
            "year_published": self.year_published,
            "availability": self.availability,
            "borrower": self.borrower,
            "date_borrowed": self.date_borrowed,
        }

    @staticmethod
    def from_dict(data: Dict):
        """Create a Book object from a dictionary."""
        return Book(
            book_id=data.get("book_id"),
            title=data.get("title"),
            author=data.get("author"),
            year_published=int(data.get("year_published")),
            availability=data.get("availability", "Available"),
            borrower=data.get("borrower"),
            date_borrowed=data.get("date_borrowed"),
        )


class Library:
    """Library backend handling books storage and operations."""
    def __init__(self, storage_file: str = DATA_FILE):
        self.storage_file = storage_file
        self.books: List[Book] = []
        self.load_books()

    def load_books(self):
        """Load books from the JSON file into memory. Create file if missing."""
        if not os.path.exists(self.storage_file):
            # create empty file
            with open(self.storage_file, "w", encoding="utf-8") as f:
                json.dump([], f, indent=4)
            self.books = []
            return

        try:
            with open(self.storage_file, "r", encoding="utf-8") as f:
                data = json.load(f)
            self.books = [Book.from_dict(item) for item in data]
        except (json.JSONDecodeError, IOError) as e:
            print("Warning: Failed to load data file. Starting with an empty library.")
            self.books = []

    def save_books(self):
        """Save the current books list to the JSON file."""
        try:
            with open(self.storage_file, "w", encoding="utf-8") as f:
                json.dump([b.to_dict() for b in self.books], f, indent=4)
        except IOError as e:
            print(f"Error: Could not save to {self.storage_file}: {e}")

    def add_book(self, book: Book) -> bool:
        """Add a book if the Book ID doesn't already exist. Return True on success."""
        if self.find_by_id(book.book_id):
            return False  # duplicate ID not allowed
        self.books.append(book)
        self.save_books()
        return True

    def view_all_books(self) -> List[Book]:
        """Return a list of all books."""
        return self.books

    def find_by_id(self, book_id: str) -> Optional[Book]:
        """Find a book by its ID."""
        for b in self.books:
            if b.book_id.strip().lower() == book_id.strip().lower():
                return b
        return None

    def find_by_title(self, title: str) -> List[Book]:
        """Find books matching the title (partial, case-insensitive)."""
        results = []
        q = title.strip().lower()
        for b in self.books:
            if q in b.title.strip().lower():
                results.append(b)
        return results

    def borrow_book(self, book_id: str, borrower_name: str) -> bool:
        """Mark a book as borrowed; record borrower name and date. Return True on success."""
        book = self.find_by_id(book_id)
        if not book:
            return False
        if book.availability.lower() != "available":
            return False
        book.availability = "Borrowed"
        book.borrower = borrower_name
        book.date_borrowed = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.save_books()
        return True

    def return_book(self, book_id: str) -> bool:
        """Return a borrowed book; clear borrower data. Return True on success."""
        book = self.find_by_id(book_id)
        if not book:
            return False
        if book.availability.lower() != "borrowed":
            return False
        book.availability = "Available"
        book.borrower = None
        book.date_borrowed = None
        self.save_books()
        return True

    def delete_book_by_id(self, book_id: str) -> bool:
        """Delete a book by ID. Return True if deleted."""
        book = self.find_by_id(book_id)
        if not book:
            return False
        self.books.remove(book)
        self.save_books()
        return True

    def delete_books_by_title(self, title: str) -> int:
        """Delete books whose title contains the provided title string. Return count deleted."""
        to_delete = [b for b in self.books if title.strip().lower() in b.title.strip().lower()]
        if not to_delete:
            return 0
        for b in to_delete:
            self.books.remove(b)
        self.save_books()
        return len(to_delete)


# -------------------------
# Helper UI / Formatting
# -------------------------
def print_book_table(books: List[Book]):
    """Print books in a formatted table."""
    if not books:
        print("\nNo books found.\n")
        return

    # calculate column widths
    id_w = max(len("Book ID"), max((len(b.book_id) for b in books), default=7))
    title_w = max(len("Title"), max((len(b.title) for b in books), default=5))
    author_w = max(len("Author"), max((len(b.author) for b in books), default=6))
    year_w = len("Year")
    avail_w = max(len("Availability"), 10)
    borrower_w = max(len("Borrower"), max((len(b.borrower) if b.borrower else 0 for b in books), default=8))

    header = f"{'Book ID'.ljust(id_w)}  {'Title'.ljust(title_w)}  {'Author'.ljust(author_w)}  {'Year'.ljust(year_w)}  {'Availability'.ljust(avail_w)}  {'Borrower'.ljust(borrower_w)}  Date Borrowed"
    print("\n" + header)
    print("-" * len(header))
    for b in books:
        borrower = b.borrower if b.borrower else ""
        date_b = b.date_borrowed if b.date_borrowed else ""
        print(f"{b.book_id.ljust(id_w)}  {b.title.ljust(title_w)}  {b.author.ljust(author_w)}  {str(b.year_published).ljust(year_w)}  {b.availability.ljust(avail_w)}  {borrower.ljust(borrower_w)}  {date_b}")
    print()


# -------------------------
# Menu / Interaction
# -------------------------
def get_input(prompt: str) -> str:
    """Wrap input to allow easy modifications/testing."""
    return input(prompt)


def add_book_ui(library: Library):
    """UI flow for adding a book."""
    try:
        print("\n--- Add Book ---")
        book_id = get_input("Enter Book ID: ").strip()
        if not book_id:
            print("Book ID cannot be empty.")
            return
        title = get_input("Enter Title: ").strip()
        author = get_input("Enter Author: ").strip()
        year_str = get_input("Enter Year Published (YYYY): ").strip()
        try:
            year = int(year_str)
        except ValueError:
            print("Invalid year. Please enter a numeric year (e.g., 2020).")
            return
        book = Book(book_id=book_id, title=title, author=author, year_published=year)
        success = library.add_book(book)
        if success:
            print("Book added successfully.")
        else:
            print("A book with that ID already exists. Use a unique Book ID.")
    except Exception as e:
        print(f"An error occurred while adding book: {e}")


def view_all_books_ui(library: Library):
    """UI flow to view all books."""
    print("\n--- View All Books ---")
    books = library.view_all_books()
    print_book_table(books)


def search_book_ui(library: Library):
    """UI flow to search book by ID or title."""
    print("\n--- Search Book ---")
    choice = get_input("Search by (1) ID or (2) Title? Enter 1 or 2: ").strip()
    if choice == "1":
        book_id = get_input("Enter Book ID: ").strip()
        book = library.find_by_id(book_id)
        if book:
            print_book_table([book])
        else:
            print("Book not found.")
    elif choice == "2":
        title = get_input("Enter Title (partial allowed): ").strip()
        results = library.find_by_title(title)
        if results:
            print_book_table(results)
        else:
            print("No books match that title.")
    else:
        print("Invalid option.")


def borrow_book_ui(library: Library):
    """UI flow to borrow a book."""
    try:
        print("\n--- Borrow Book ---")
        book_id = get_input("Enter Book ID to borrow: ").strip()
        book = library.find_by_id(book_id)
        if not book:
            print("Book not found.")
            return
        if book.availability.lower() != "available":
            print("Book is not available for borrowing.")
            return
        borrower_name = get_input("Enter borrower's full name: ").strip()
        if not borrower_name:
            print("Borrower's name cannot be empty.")
            return
        success = library.borrow_book(book_id, borrower_name)
        if success:
            print(f"Book '{book.title}' borrowed successfully by {borrower_name}.")
        else:
            print("Failed to borrow book.")
    except Exception as e:
        print(f"An error occurred while borrowing: {e}")


def return_book_ui(library: Library):
    """UI flow to return a book."""
    try:
        print("\n--- Return Book ---")
        book_id = get_input("Enter Book ID to return: ").strip()
        book = library.find_by_id(book_id)
        if not book:
            print("Book not found.")
            return
        if book.availability.lower() != "borrowed":
            print("This book is not currently marked as borrowed.")
            return
        success = library.return_book(book_id)
        if success:
            print(f"Book '{book.title}' returned successfully.")
        else:
            print("Failed to return book.")
    except Exception as e:
        print(f"An error occurred while returning: {e}")


def delete_book_ui(library: Library):
    """UI flow to delete book(s) - bonus feature."""
    try:
        print("\n--- Delete Book (Bonus) ---")
        choice = get_input("Delete by (1) ID or (2) Title? Enter 1 or 2: ").strip()
        if choice == "1":
            book_id = get_input("Enter Book ID to delete: ").strip()
            success = library.delete_book_by_id(book_id)
            if success:
                print("Book deleted successfully.")
            else:
                print("Book not found. No deletion performed.")
        elif choice == "2":
            title = get_input("Enter Title (partial allowed) - all matches will be deleted: ").strip()
            count = library.delete_books_by_title(title)
            if count > 0:
                print(f"Deleted {count} book(s) matching the title.")
            else:
                print("No matching books found. No deletion performed.")
        else:
            print("Invalid option.")
    except Exception as e:
        print(f"An error occurred while deleting book(s): {e}")


def main_menu():
    """Main loop for the optional front-end menu."""
    lib = Library()
    while True:
        print("\n==== ROCKVIEW LIBRARY MANAGEMENT SYSTEM ====")
        print("1. Add Book")
        print("2. View All Books")
        print("3. Search Book")
        print("4. Borrow Book")
        print("5. Return Book")
        print("6. Delete Book")
        print("7. Exit")
        choice = get_input("Enter your choice: ").strip()
        if choice == "1":
            add_book_ui(lib)
        elif choice == "2":
            view_all_books_ui(lib)
        elif choice == "3":
            search_book_ui(lib)
        elif choice == "4":
            borrow_book_ui(lib)
        elif choice == "5":
            return_book_ui(lib)
        elif choice == "6":
            delete_book_ui(lib)
        elif choice == "7":
            print("Exiting. Goodbye!")
            break
        else:
            print("Invalid choice. Please enter a number between 1 and 7.")


if __name__ == "__main__":
    # Entry point. Run the menu.
    try:
        main_menu()
    except KeyboardInterrupt:
        print("\nProgram interrupted. Exiting.")
