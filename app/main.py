from fastapi import FastAPI
from app.routers import auth, users
from app.routers import book_store
from app.routers import book
from app.routers import customer
from app.routers import cart 
from app.routers import cart_item
from app.routers import order
# from app.routers import order


app = FastAPI()

# user-auth
app.include_router(auth.router)
app.include_router(users.router)
app.include_router(book.router)
app.include_router(customer.router)
app.include_router(cart.router)
app.include_router(cart_item.router)
app.include_router(order.router)


#book-store
app.include_router(book_store.router)


@app.get("/")
def read_root():
    return {"message": "Welcome to Book Store API"}


