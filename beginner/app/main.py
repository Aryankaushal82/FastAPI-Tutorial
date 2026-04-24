from fastapi import FastAPI, HTTPException, Query
from app.services.MotoItems import getMotoItems

app = FastAPI()

@app.get("/")
def read_root():
    return {"Hello": "World"}

@app.get("/items/{id}")
def get_products(id:int):
    products = ["apple", "banana", "orange"]
    return products[id] if id<len(products) else HTTPException(status_code=404,detail="Item not Found")


@app.get("/motoitems")
def get_moto_items():
    items = getMotoItems()
    return items



@app.get("/search_products")
def search_products_by_filter(moto:str = Query(default=None, min_length=3, max_length=50, regex="^[a-zA-Z0-9 ]+$", description=
    "Search query for products. Must be between 3 and 50 characters, and can only contain letters, numbers, and spaces.")):
    items = getMotoItems()
    moto = moto.strip() if moto else None
    if not moto:        
        raise HTTPException(status_code=400, detail="Query parameter 'moto' is required")
    if not items:
        raise HTTPException(status_code=404, detail="No items found")
    filtered_items = list(filter(lambda item: moto.lower() in item.get("model").lower(), items))
    if not filtered_items:
        raise HTTPException(status_code=404, detail="No items match the search query")
    return filtered_items