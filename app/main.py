from fastapi import FastAPI
from app.routers import auth, users
from app.routers import book_store
from app.routers import book

app = FastAPI()

# user-auth
app.include_router(auth.router)
app.include_router(users.router)
app.include_router(book.router)


#book-store
app.include_router(book_store.router)


@app.get("/")
def read_root():
    return {"message": "Welcome to Book Store API"}


