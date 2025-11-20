"""
library_management_sample.py
Rockview University - ICT214 (Python Programming)
School Library Management System (Backend + Text Menu Frontend)

Instructions:
- Save this file as library_management_<StudentNumber>.py
- Run with: python library_management_<StudentNumber>.py
- Data stored in 'books.json' in the same folder.

Author: Daniel (you can add your full name & student number)
"""

import json
import os
from datetime import datetime
from typing import List, Optional

DATA_FILE = "books.json"


class Book:
    """Represents a single book record."""

    def __init__(self, book_id: str, title: str, author: str, year_published: int,
                 available: bool = True, borrower: Optional[str] = None,
                 date_borrowed: Optional[str] = None):
        self.book_id = book_id
        self.title = title
        self.author = author
        self.year_published = int(year_published)
        self.available = bool(available)
        self.borrower = borrower
        self.date_borrowed = date_borrowed

    def to_dict(self) -> dict:
        """Convert Book to dict for JSON storage."""
        return {
            "book_id": self.book_id,
            "title": self.title,
            "author": self.author,
            "year_published": self.year_published,
            "available": self.available,
            "borrower": self.borrower,
            "date_borrowed": self.date_borrowed
        }

    @staticmethod
    def from_dict(data: dict):
        """Create Book from dict."""
        return Book(
            book_id=data["book_id"],
            title=data["title"],
            author=data["author"],
            year_published=data["year_published"],
            available=data.get("available", True),
            borrower=data.get("borrower"),
            date_borrowed=data.get("date_borrowed")
        )


class Library:
    """Library system handling book records and file persistence."""

    def __init__(self, data_file: str = DATA_FILE):
        self.data_file = data_file
        self.books: List[Book] = []
        self.load_books()

    def load_books(self):
        """Load books from JSON file, if it exists."""
        try:
            if os.path.exists(self.data_file):
                with open(self.data_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    self.books = [Book.from_dict(item) for item in data]
            else:
                self.books = []
        except (json.JSONDecodeError, IOError) as e:
            print(f"[Error] Could not load data file: {e}")
            self.books = []

    def save_books(self):
        """Save current books list to JSON file."""
        try:
            with open(self.data_file, "w", encoding="utf-8") as f:
                json.dump([b.to_dict() for b in self.books], f, indent=4)
        except IOError as e:
            print(f"[Error] Could not save data file: {e}")

    def add_book(self, book: Book) -> bool:
        """Add a new book if book_id doesn't exist. Returns True on success."""
        if self.find_by_id(book.book_id):
            return False
        self.books.append(book)
        self.save_books()
        return True

    def view_all_books(self) -> List[Book]:
        """Return all books (list)."""
        return self.books

    def find_by_id(self, book_id: str) -> Optional[Book]:
        """Find a book by exact ID (case-insensitive)."""
        search_id = book_id.strip().lower()
        for b in self.books:
            if b.book_id.strip().lower() == search_id:
                return b
        return None

    def search_by_title(self, title_query: str) -> List[Book]:
        """Search books by (partial) title, case-insensitive."""
        q = title_query.strip().lower()
        results = [b for b in self.books if q in b.title.lower()]
        return results

    def borrow_book(self, book_id: str, borrower_name: str) -> bool:
        """Mark book as borrowed, store borrower and date. Returns True if successful."""
        book = self.find_by_id(book_id)
        if not book:
            return False
        if not book.available:
            return False
        book.available = False
        book.borrower = borrower_name.strip()
        book.date_borrowed = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.save_books()
        return True

    def return_book(self, book_id: str) -> bool:
        """Return a borrowed book. Returns True if successful."""
        book = self.find_by_id(book_id)
        if not book:
            return False
        if book.available:
            return False
        book.available = True
        book.borrower = None
        book.date_borrowed = None
        self.save_books()
        return True

    def delete_book(self, identifier: str) -> bool:
        """
        Delete by ID or exact title (case-insensitive).
        Returns True if a record was deleted.
        """
        ident = identifier.strip().lower()
        for idx, b in enumerate(self.books):
            if b.book_id.strip().lower() == ident or b.title.strip().lower() == ident:
                del self.books[idx]
                self.save_books()
                return True
        return False


# ------- Utility functions for the text menu frontend -------

def print_table(books: List[Book]):
    """Nicely prints a table of books."""
    if not books:
        print("No books found.")
        return

    # Column widths
    id_w = max(6, max(len(b.book_id) for b in books))
    title_w = max(6, max(len(b.title) for b in books))
    author_w = max(6, max(len(b.author) for b in books))
    year_w = 6
    avail_w = 10

    header = f"{'Book ID'.ljust(id_w)}  {'Title'.ljust(title_w)}  {'Author'.ljust(author_w)}  {'Year'.ljust(year_w)}  {'Status'.ljust(avail_w)}  Borrower  Date Borrowed"
    print(header)
    print("-" * len(header))
    for b in books:
        status = "Available" if b.available else "Borrowed"
        borrower = b.borrower if b.borrower else "-"
        date_b = b.date_borrowed if b.date_borrowed else "-"
        print(f"{b.book_id.ljust(id_w)}  {b.title.ljust(title_w)}  {b.author.ljust(author_w)}  {str(b.year_published).ljust(year_w)}  {status.ljust(avail_w)}  {borrower}  {date_b}")


def safe_input(prompt: str) -> str:
    """Safe input wrapper handling KeyboardInterrupt."""
    try:
        return input(prompt)
    except KeyboardInterrupt:
        print("\nInput cancelled by user.")
        return ""


def main_menu():
    lib = Library()
    while True:
        print("\n==== ROCKVIEW LIBRARY MANAGEMENT SYSTEM ====")
        print("1. Add Book")
        print("2. View All Books")
        print("3. Search Book")
        print("4. Borrow Book")
        print("5. Return Book")
        print("6. Delete Book (Bonus)")
        print("7. Exit")
        choice = safe_input("Enter your choice: ").strip()

        if choice == "1":
            print("\n--- Add Book ---")
            bid = safe_input("Book ID: ").strip()
            if not bid:
                print("Book ID cannot be empty.")
                continue
            title = safe_input("Title: ").strip()
            author = safe_input("Author: ").strip()
            year_str = safe_input("Year Published (e.g., 2019): ").strip()
            try:
                year = int(year_str)
            except ValueError:
                print("Invalid year. Must be a number.")
                continue
            book = Book(book_id=bid, title=title, author=author, year_published=year)
            if lib.add_book(book):
                print("Book added successfully.")
            else:
                print("A book with that ID already exists. Use a unique Book ID.")

        elif choice == "2":
            print("\n--- All Books ---")
            books = lib.view_all_books()
            print_table(books)

        elif choice == "3":
            print("\n--- Search Book ---")
            q = safe_input("Search by (1) ID or (2) Title? Enter 1 or 2: ").strip()
            if q == "1":
                bid = safe_input("Enter Book ID: ").strip()
                book = lib.find_by_id(bid)
                if book:
                    print_table([book])
                else:
                    print("Book not found.")
            elif q == "2":
                title_q = safe_input("Enter title or part of title: ").strip()
                results = lib.search_by_title(title_q)
                print_table(results)
            else:
                print("Invalid option.")

        elif choice == "4":
            print("\n--- Borrow Book ---")
            bid = safe_input("Enter Book ID to borrow: ").strip()
            book = lib.find_by_id(bid)
            if not book:
                print("Book not found.")
                continue
            if not book.available:
                print("Book already borrowed by:", book.borrower)
                continue
            borrower = safe_input("Borrower Name: ").strip()
            if not borrower:
                print("Borrower name cannot be empty.")
                continue
            if lib.borrow_book(bid, borrower):
                print(f"Book '{book.title}' borrowed by {borrower}.")
            else:
                print("Could not borrow the book. Try again.")

        elif choice == "5":
            print("\n--- Return Book ---")
            bid = safe_input("Enter Book ID to return: ").strip()
            book = lib.find_by_id(bid)
            if not book:
                print("Book not found.")
                continue
            if book.available:
                print("This book is already marked as available.")
                continue
            if lib.return_book(bid):
                print(f"Book '{book.title}' successfully returned.")
            else:
                print("Could not return the book. Try again.")

        elif choice == "6":
            print("\n--- Delete Book (Bonus) ---")
            ident = safe_input("Enter Book ID or exact Title to delete: ").strip()
            confirm = safe_input(f"Type 'YES' to confirm deletion of '{ident}': ").strip()
            if confirm == "YES":
                if lib.delete_book(ident):
                    print("Book deleted successfully.")
                else:
                    print("No matching book found to delete.")
            else:
                print("Deletion cancelled.")

        elif choice == "7":
            print("Exiting. Goodbye.")
            break

        else:
            print("Invalid choice. Enter a number between 1 and 7.")


if __name__ == "__main__":
    main_menu()
