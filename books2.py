from typing import Optional

from fastapi import FastAPI, Path, Query, HTTPException
from pydantic import BaseModel, Field
from starlette import status

app = FastAPI()

class Book:
    id: int
    title: str
    author: str
    description: str
    rating: int
    published_date: int


    def __init__(self,id,title,author,description, rating, published_date):
        self.id = id
        self.title = title
        self.author = author
        self.description = description
        self.rating = rating
        self.published_date = published_date

class BookRequest(BaseModel):
    id: Optional[int] = Field(description="ID is not needed on create", default=None)
    title: str
    author: str
    description: str
    rating: int
    title: str = Field(min_length=3)
    author: str = Field(min_length=3)
    description: str = Field(min_length=3, max_length=100)
    rating: int = Field(gt=0, lt=11)
    published_date: int


    model_config = {
        "json_schema_extra" : {
            "example": {
                "title": "A new book",
                "author": "Rodrigo",
                "description": "Description",
                "rating": 8,
                "published_date": 2009
            }
        }
    }

BOOKS = [
    Book(1, "Computer Science", "Rodrigo", "To begin programming", 5, 2009),
    Book(2, "Computer Hardware", "Rodrigo", "To have a description", 5, 1909),
    Book(3, "Computer Software", "Author 1", "To being programming", 4, 2002),
    Book(4, "Python", "Author 2", "Description", 3, 2009),
    Book(5, "Computer OOP", "Author 3", "Description", 5, 2005)

]


@app.get("/books", status_code=status.HTTP_200_OK)
async def get_books():
    return BOOKS

@app.get("/books/{id}",  status_code=status.HTTP_200_OK)
async def get_book_by_id(id: int = Path(gt = 0)):
    for book in BOOKS:
        if book.id == id:
            return book
    raise HTTPException(status_code=404, detail="Book not found")

@app.get("/books/by_date/",  status_code=status.HTTP_200_OK)
async def get_book_by_date(published_date: int = Query(gt = 1200, lt = 2100)):
    books = []
    for book in BOOKS:
        if book.published_date == published_date:
            books.append(book)
    return books

@app.get("/books/by_date/{published_date}",  status_code=status.HTTP_200_OK)
async def get_book_by_date(published_date: int = Query(gt = 1200, lt = 2100)):
    books = []
    for book in BOOKS:
        if book.published_date == published_date:
            books.append(book)
    return books

@app.get("/books/",  status_code=status.HTTP_200_OK)
async def get_book_by_rating(rating: int = Query(gt = 0, lt = 11)):
    books = []
    for book in BOOKS:
        if book.rating == rating:
            books.append(book)
    return books

@app.post("/create_book", status_code=status.HTTP_201_CREATED)
async def create_book(body : BookRequest):
    new_book = Book(**body.model_dump())
    for book in BOOKS:
        if book.title != new_book.title:
            BOOKS.append(find_book_id(new_book))

def find_book_id(book : Book):
    #book.id = 1 if len(BOOKS) == 0 else BOOKS[-1].id +1
    if len(BOOKS) > 0:
        book.id = BOOKS[-1].id +1
    return book

@app.put("/books/update_book", status_code=status.HTTP_204_NO_CONTENT)
async def update_book(book:BookRequest):
    book_changed = False
    for i in range(len(BOOKS)):
        if BOOKS[i].id == book.id:
            BOOKS[i] = book
            book_changed = True
    if not book_changed:
        raise HTTPException(status_code=404, detail="Book not found")

#@app.delete("/books/delete/{id}")
#async def delete_book(id:int):
#    for book in BOOKS:
#        if book.id == id:
#            BOOKS.remove(book)

@app.delete("/books/delete/{id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_book(id:int = Path(gt = 0)):
    book_changed = False
    for i in range(len(BOOKS)):
        if BOOKS[i].id == id:
            BOOKS.pop(i)
            book_changed = True
            break
    if not book_changed:
        raise HTTPException(status_code=404, detail="Book not found")