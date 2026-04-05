import mysql.connector
from datetime import datetime, timedelta

conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="YOUR_PASSWORD"
)

cursor = conn.cursor()

cursor.execute("CREATE DATABASE IF NOT EXISTS library_db")

conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="YOUR_PASSWORD",
    database="library_db"
)

cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS books (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(255),
    author VARCHAR(255),
    available BOOLEAN DEFAULT TRUE
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS issued_books (
    id INT AUTO_INCREMENT PRIMARY KEY,
    book_id INT,
    user_name VARCHAR(255),
    issue_date DATE,
    return_date DATE,
    returned BOOLEAN DEFAULT FALSE
)
""")


def add_book():
    title = input("Enter book title: ")
    author = input("Enter author: ")

    cursor.execute(
        "INSERT INTO books (title, author) VALUES (%s, %s)",
        (title, author)
    )
    conn.commit()
    print("✅ Book added")


def view_books():
    cursor.execute("SELECT * FROM books")
    books = cursor.fetchall()

    print("\n📚 All Books:")
    for book in books:
        print(book)


def search_book():
    keyword = input("Enter title keyword: ")

    cursor.execute(
        "SELECT * FROM books WHERE title LIKE %s",
        (f"%{keyword}%",)
    )

    results = cursor.fetchall()

    print("\n🔍 Search Results:")
    for book in results:
        print(book)


def issue_book():
    book_id = int(input("Enter book ID to issue: "))
    user_name = input("Enter user name: ")

    cursor.execute("SELECT available FROM books WHERE id=%s", (book_id,))
    result = cursor.fetchone()

    if result and result[0]:
        issue_date = datetime.now().date()
        return_date = issue_date + timedelta(days=7)

        cursor.execute("""
        INSERT INTO issued_books (book_id, user_name, issue_date, return_date)
        VALUES (%s, %s, %s, %s)
        """, (book_id, user_name, issue_date, return_date))

        cursor.execute(
            "UPDATE books SET available=FALSE WHERE id=%s",
            (book_id,)
        )

        conn.commit()
        print("✅ Book issued")
        print(f"Return by: {return_date}")

    else:
        print("❌ Book not available")


def return_book():
    book_id = int(input("Enter book ID to return: "))

    cursor.execute("""
    SELECT id, return_date FROM issued_books 
    WHERE book_id=%s AND returned=FALSE
    """, (book_id,))

    record = cursor.fetchone()

    if record:
        issue_id, return_date = record
        today = datetime.now().date()

        if today > return_date:
            days_late = (today - return_date).days
            fine = days_late * 5
            print(f"⚠️ Late return! Fine: ₹{fine}")
        else:
            print("✅ Returned on time")

        cursor.execute(
            "UPDATE issued_books SET returned=TRUE WHERE id=%s",
            (issue_id,)
        )

        cursor.execute(
            "UPDATE books SET available=TRUE WHERE id=%s",
            (book_id,)
        )

        conn.commit()
        print("✅ Book returned")

    else:
        print("❌ No active issue found")


def view_issued_books():
    cursor.execute("SELECT * FROM issued_books")
    records = cursor.fetchall()

    print("\n📖 Issued Books:")
    for r in records:
        print(r)



def menu():
    while True:
        print("\n====== LIBRARY MENU ======")
        print("1. Add Book")
        print("2. View Books")
        print("3. Search Book")
        print("4. Issue Book")
        print("5. Return Book")
        print("6. View Issued Books")
        print("7. Exit")

        choice = input("Enter choice: ")

        if choice == "1":
            add_book()
        elif choice == "2":
            view_books()
        elif choice == "3":
            search_book()
        elif choice == "4":
            issue_book()
        elif choice == "5":
            return_book()
        elif choice == "6":
            view_issued_books()
        elif choice == "7":
            print("👋 Exiting...")
            break
        else:
            print("❌ Invalid choice")


menu()