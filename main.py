# Library Management System
# My beginner python project - uses classes, lists, dicts and json for saving

import json
import os

# all the data gets saved in this file
DATA_FILE = "library_data.json"


class Book:
    def __init__(self, book_id, title, author, quantity):
        self.book_id = book_id
        self.title = title
        self.author = author
        self.quantity = quantity
        self.available = quantity  # copies that are not borrowed

    # turn the book into a dict so json can save it
    def to_dict(self):
        return {
            "book_id": self.book_id,
            "title": self.title,
            "author": self.author,
            "quantity": self.quantity,
            "available": self.available,
        }

    # make a Book back from a dict (used when loading the file)
    @staticmethod
    def from_dict(data):
        book = Book(data["book_id"], data["title"], data["author"], data["quantity"])
        book.available = data.get("available", data["quantity"])
        return book


class Library:
    def __init__(self):
        self.books = {}     # book_id -> Book
        self.borrowed = {}  # student name -> list of book ids
        self.load_data()

    def load_data(self):
        if not os.path.exists(DATA_FILE):
            print("No saved data found, starting fresh.")
            return

        try:
            with open(DATA_FILE, "r") as f:
                data = json.load(f)
            for b in data.get("books", []):
                book = Book.from_dict(b)
                self.books[book.book_id] = book
            self.borrowed = data.get("borrowed", {})
            print("Data loaded.")
        except Exception as e:
            # file is broken or unreadable, so just start empty
            print("Could not load data:", e)
            self.books = {}
            self.borrowed = {}

    def save_data(self):
        data = {
            "books": [book.to_dict() for book in self.books.values()],
            "borrowed": self.borrowed,
        }
        with open(DATA_FILE, "w") as f:
            json.dump(data, f, indent=4)

    def add_book(self):
        print("\n--- Add a Book ---")
        book_id = input("Book ID (like B101): ").strip().upper()
        if book_id in self.books:
            print("That ID is already used.")
            return

        title = input("Title: ").strip()
        author = input("Author: ").strip()

        try:
            quantity = int(input("How many copies? "))
        except ValueError:
            print("That's not a number.")
            return

        if quantity <= 0:
            print("Copies must be more than 0.")
            return

        self.books[book_id] = Book(book_id, title, author, quantity)
        self.save_data()
        print(f"Added '{title}'.")

    def view_all_books(self):
        print("\n--- All Books ---")
        if not self.books:
            print("The library has no books yet.")
            return

        print(f"{'ID':<10} {'Title':<30} {'Author':<20} {'Total':<8} {'Available':<10}")
        print("-" * 80)
        for book in self.books.values():
            # cut long titles/authors so the table stays neat
            print(f"{book.book_id:<10} {book.title[:28]:<30} {book.author[:18]:<20} "
                  f"{book.quantity:<8} {book.available:<10}")

    def search_book(self):
        print("\n--- Search ---")
        keyword = input("Type a title or author: ").strip().lower()

        found = False
        for book in self.books.values():
            if keyword in book.title.lower() or keyword in book.author.lower():
                print(f"\n{book.book_id} | {book.title} by {book.author}")
                print(f"Copies available: {book.available} out of {book.quantity}")
                found = True

        if not found:
            print("Nothing found.")

    def borrow_book(self):
        print("\n--- Borrow a Book ---")
        student = input("Student name: ").strip()
        if student == "":
            print("Name can't be empty.")
            return

        book_id = input("Book ID: ").strip().upper()
        if book_id not in self.books:
            print("No book with that ID.")
            return

        book = self.books[book_id]
        if book.available <= 0:
            print("Sorry, no copies left right now.")
            return

        # one student shouldn't take the same book twice
        if book_id in self.borrowed.get(student, []):
            print("This student already has this book.")
            return

        book.available -= 1
        self.borrowed.setdefault(student, []).append(book_id)
        self.save_data()
        print(f"{student} borrowed '{book.title}'. Copies left: {book.available}")

    def return_book(self):
        print("\n--- Return a Book ---")
        student = input("Student name: ").strip()
        if not self.borrowed.get(student):
            print("This student hasn't borrowed anything.")
            return

        print(f"\n{student} has these books:")
        for i, bid in enumerate(self.borrowed[student], 1):
            book = self.books.get(bid)
            title = book.title if book else "Unknown"
            print(f"{i}. {bid} - {title}")

        book_id = input("Book ID to return: ").strip().upper()
        if book_id not in self.borrowed[student]:
            print("They didn't borrow that one.")
            return

        self.borrowed[student].remove(book_id)
        # if the student has nothing left, remove them from the dict
        if not self.borrowed[student]:
            del self.borrowed[student]

        if book_id in self.books:
            self.books[book_id].available += 1
            print(f"Returned! Copies available now: {self.books[book_id].available}")
        self.save_data()

    def view_borrowed(self):
        print("\n--- Borrowed Books ---")
        if not self.borrowed:
            print("Nobody has borrowed anything.")
            return

        for student, book_ids in self.borrowed.items():
            print(f"\n{student}:")
            for bid in book_ids:
                book = self.books.get(bid)
                title = book.title if book else "Unknown"
                print(f"  - {bid}: {title}")

    def remove_book(self):
        print("\n--- Remove a Book ---")
        book_id = input("Book ID to remove: ").strip().upper()
        if book_id not in self.books:
            print("No book with that ID.")
            return

        # can't remove it if someone still has a copy
        for student, ids in self.borrowed.items():
            if book_id in ids:
                print("Can't remove, a copy is still borrowed.")
                return

        title = self.books[book_id].title
        del self.books[book_id]
        self.save_data()
        print(f"Removed '{title}'.")


def show_menu():
    print("\n" + "=" * 40)
    print("   LIBRARY MANAGEMENT SYSTEM")
    print("=" * 40)
    print("1. Add Book")
    print("2. View All Books")
    print("3. Search Book")
    print("4. Borrow Book")
    print("5. Return Book")
    print("6. View Borrowed Books")
    print("7. Remove Book")
    print("8. Exit")
    print("=" * 40)


def main():
    library = Library()

    # a few books to play with on the first run
    if not library.books:
        print("\nAdding some sample books...")
        samples = [
            Book("B101", "Python Crash Course", "Eric Matthes", 5),
            Book("B102", "Clean Code", "Robert C. Martin", 3),
            Book("B103", "The Alchemist", "Paulo Coelho", 4),
            Book("B104", "Atomic Habits", "James Clear", 6),
            Book("B105", "Introduction to Algorithms", "CLRS", 2),
        ]
        for b in samples:
            library.books[b.book_id] = b
        library.save_data()

    while True:
        show_menu()
        choice = input("Choose (1-8): ").strip()

        if choice == "1":
            library.add_book()
        elif choice == "2":
            library.view_all_books()
        elif choice == "3":
            library.search_book()
        elif choice == "4":
            library.borrow_book()
        elif choice == "5":
            library.return_book()
        elif choice == "6":
            library.view_borrowed()
        elif choice == "7":
            library.remove_book()
        elif choice == "8":
            print("\nGoodbye! Everything is saved.")
            break
        else:
            print("Please pick a number from 1 to 8.")

        input("\nPress Enter to continue...")


if __name__ == "__main__":
    main()