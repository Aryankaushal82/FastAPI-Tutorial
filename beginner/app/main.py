from fastapi import FastAPI, HTTPException

app = FastAPI()

@app.get("/")
def read_root():
    return {"Hello": "World"}

@app.get("/items/{id}")
def get_products(id:int):
    products = ["apple", "banana", "orange"]
    return products[id] if id<len(products) else HTTPException(status_code=404,detail="Item not Found")