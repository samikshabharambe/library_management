from flask import Flask, render_template, request, redirect, url_for
import json
import os

app = Flask(__name__)

BOOKS_FILE = 'books.json'
FINES_FILE = 'fines.json'

# A curated list of famous books (used cyclically to reach 500)
FAMOUS = [
    ("To Kill a Mockingbird","Harper Lee"),("1984","George Orwell"),("The Great Gatsby","F. Scott Fitzgerald"),
    ("Pride and Prejudice","Jane Austen"),("The Catcher in the Rye","J.D. Salinger"),("Moby-Dick","Herman Melville"),
    ("The Hobbit","J.R.R. Tolkien"),("Fahrenheit 451","Ray Bradbury"),("Jane Eyre","Charlotte Brontë"),
    ("War and Peace","Leo Tolstoy"),("Crime and Punishment","Fyodor Dostoevsky"),("Brave New World","Aldous Huxley"),
    ("Wuthering Heights","Emily Brontë"),("The Odyssey","Homer"),("The Lord of the Rings","J.R.R. Tolkien"),
    ("Animal Farm","George Orwell"),("The Kite Runner","Khaled Hosseini"),("Harry Potter and the Sorcerer's Stone","J.K. Rowling"),
    ("The Alchemist","Paulo Coelho"),("Les Misérables","Victor Hugo"),("The Chronicles of Narnia","C.S. Lewis"),
    ("One Hundred Years of Solitude","Gabriel García Márquez"),("The Divine Comedy","Dante Alighieri"),
    ("Don Quixote","Miguel de Cervantes"),("A Tale of Two Cities","Charles Dickens"),("The Brothers Karamazov","Fyodor Dostoevsky"),
    ("Anna Karenina","Leo Tolstoy"),("Madame Bovary","Gustave Flaubert"),("The Picture of Dorian Gray","Oscar Wilde"),
    ("Dracula","Bram Stoker"),("The Stranger","Albert Camus"),("The Sun Also Rises","Ernest Hemingway"),
    ("Heart of Darkness","Joseph Conrad"),("A Clockwork Orange","Anthony Burgess"),("Slaughterhouse-Five","Kurt Vonnegut"),
    ("The Grapes of Wrath","John Steinbeck"),("Beloved","Toni Morrison"),("The Old Man and the Sea","Ernest Hemingway"),
    ("The Sound and the Fury","William Faulkner"),("The Handmaid's Tale","Margaret Atwood"),
    ("Invisible Man","Ralph Ellison"),("Gone with the Wind","Margaret Mitchell"),("The Road","Cormac McCarthy"),
    ("The Hobbit","J.R.R. Tolkien"),("Rebecca","Daphne du Maurier"),("The Bell Jar","Sylvia Plath"),
    ("The Color Purple","Alice Walker"),("Life of Pi","Yann Martel"),("The Count of Monte Cristo","Alexandre Dumas"),
    ("The Trial","Franz Kafka"),("The Metamorphosis","Franz Kafka"),("The Iliad","Homer")
]

def init_books():
    """Create books.json with 500 entries if not present."""
    if not os.path.exists(BOOKS_FILE):
        books = []
        total = 500
        for i in range(1, total+1):
            title, author = FAMOUS[(i-1) % len(FAMOUS)]
            books.append({
                "num": i,
                "book_id": f"edulib{str(i).zfill(3)}",
                "title": title,
                "author": author,
                "status": "Not Issued",
                "student": "",
                "enroll": ""
            })
        with open(BOOKS_FILE, 'w', encoding='utf-8') as f:
            json.dump(books, f, indent=2, ensure_ascii=False)

def load_books():
    if not os.path.exists(BOOKS_FILE):
        init_books()
    with open(BOOKS_FILE, 'r', encoding='utf-8') as f:
        return json.load(f)

def save_books(books):
    with open(BOOKS_FILE, 'w', encoding='utf-8') as f:
        json.dump(books, f, indent=2, ensure_ascii=False)

def init_fines():
    if not os.path.exists(FINES_FILE):
        # create 50 empty rows
        rows = []
        for _ in range(50):
            rows.append({
                "student": "",
                "enroll": "",
                "book_name": "",
                "book_id": "",
                "status": ""  # Paid / Pending or blank
            })
        with open(FINES_FILE, 'w', encoding='utf-8') as f:
            json.dump(rows, f, indent=2, ensure_ascii=False)

def load_fines():
    if not os.path.exists(FINES_FILE):
        init_fines()
    with open(FINES_FILE, 'r', encoding='utf-8') as f:
        return json.load(f)

def save_fines(rows):
    with open(FINES_FILE, 'w', encoding='utf-8') as f:
        json.dump(rows, f, indent=2, ensure_ascii=False)

# Initialize files on startup
init_books()
init_fines()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/books')
def books_page():
    books = load_books()
    return render_template('books.html', books=books)

@app.route('/issue', methods=['GET','POST'])
def issue_page():
    books = load_books()
    issued_list = [b for b in books if b['status'] == 'Issued']
    message = ''
    if request.method == 'POST':
        student = request.form.get('student','').strip()
        enroll = request.form.get('enroll','').strip()
        book_id = request.form.get('book_id','').strip().lower()
        if not student or not enroll or not book_id:
            message = 'Please fill all fields.'
        else:
            updated = False
            for b in books:
                if b['book_id'].lower() == book_id:
                    if b['status'] == 'Not Issued':
                        b['status'] = 'Issued'
                        b['student'] = student
                        b['enroll'] = enroll
                        updated = True
                        message = f"Book {b['book_id']} issued to {student}."
                    else:
                        message = f"Book {b['book_id']} is already issued."
                    break
            else:
                message = "Book ID not found."
            if updated:
                save_books(books)
                issued_list = [b for b in books if b['status'] == 'Issued']
    return render_template('issue_book.html', message=message, issued=issued_list)

@app.route('/return', methods=['GET','POST'])
def return_page():
    books = load_books()
    message = ''
    if request.method == 'POST':
        book_id = request.form.get('book_id','').strip().lower()
        student = request.form.get('student','').strip()
        enroll = request.form.get('enroll','').strip()
        if not book_id or not student or not enroll:
            message = "Please fill all fields."
        else:
            found = False
            for b in books:
                if b['book_id'].lower() == book_id:
                    found = True
                    if b['status'] == 'Issued' and b['student'].strip().lower() == student.lower() and b['enroll'].strip().lower() == enroll.lower():
                        b['status'] = 'Not Issued'
                        b['student'] = ""
                        b['enroll'] = ""
                        save_books(books)
                        message = f"Book {b['book_id']} returned successfully."
                    else:
                        message = "Book not issued to this student (check details)."
                    break
            if not found:
                message = "Book ID not found."
    return render_template('return_book.html', message=message)

@app.route('/fines', methods=['GET','POST'])
def fines_page():
    rows = load_fines()
    message = ''
    if request.method == 'POST':
        # Update rows from form inputs (50 rows)
        for i in range(50):
            rows[i]['student'] = request.form.get(f'student_{i}', '').strip()
            rows[i]['enroll']  = request.form.get(f'enroll_{i}', '').strip()
            rows[i]['book_name'] = request.form.get(f'bookname_{i}', '').strip()
            rows[i]['book_id'] = request.form.get(f'bookid_{i}', '').strip()
            rows[i]['status'] = request.form.get(f'status_{i}', '').strip()
        save_fines(rows)
        message = 'Fines saved successfully.'
    return render_template('fines.html', rows=rows, message=message)

if __name__ == '__main__':
    app.run(debug=True)
