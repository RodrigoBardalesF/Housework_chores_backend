from fastapi import Body, FastAPI

app = FastAPI()

BOOKS = [
    {'title': 'Title One', 'author': 'Author One', 'category': 'science'},
    {'title': 'Title Two', 'author': 'Author Two', 'category': 'science'},
    {'title': 'Title Three', 'author': 'Author One', 'category': 'history'},
    {'title': 'Title Four', 'author': 'Author One', 'category': 'math'},
    {'title': 'Title Five', 'author': 'Author Five', 'category': 'math'},
    {'title': 'Title Six', 'author': 'Author Two', 'category': 'math'}
]

@app.get("/books")
async def read_all_books():
    return BOOKS

@app.get("/books/{title}")
async def get_book_by_title(title: str):
    for book in BOOKS:
        if book["title"].casefold() == title.casefold():
            return book
    return None

@app.get("/books/{author}")
async def get_by_author_category(author:str, category:str):
    for book in BOOKS:
        if book["author"].casefold() == author.casefold() and book["category"].casefold()== category:
            return book
    return None

@app.get("/get_books/{all_author_books}")
async def get_all_books_by_author(all_author_books:str):
    books = []
    for book in BOOKS:
        if book["author"].casefold() == all_author_books.casefold():
            books.append(book)
    return books

@app.post("books/add_book")
async def add_book(title:str, author:str, category:str):
    BOOKS.append({"title": title, "author":author, "category":category})

@app.post("books/add_another_ book")
async def add_book(new_book = Body()):
    BOOKS.append(new_book)
    return new_book

@app.put("books/update")
async def update_book(book = Body()):
    for i in range(len(BOOKS)):
        if BOOKS[i]["title"].casefold() == book["title"].casefold():
            BOOKS[i] = book

@app.delete("books/deleted/{title}")
async def delete_book(title:str):
    for i in range(len(BOOKS)):
        if BOOKS[i]["title"].casefold() == title.casefold():
            BOOKS.pop(i)