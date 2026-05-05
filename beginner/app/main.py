from fastapi import FastAPI, HTTPException, Query, Path
from app.services.MotoItems import getMotoItems
from app.data.mockdata import data as mockData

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


@app.get("/bike/products")
def get_bike_products():
    return mockData


@app.get("/bike/product/{id}")
def get_bike_product_by_id(id:int=Path(...,description="The ID of the bike product to retrieve", gt=0))->dict:
    item = [item for item in mockData if item.get("id") == id]
    if not item or len(item) == 0:
        raise HTTPException(status_code=404, detail="Bike product not found")
    return item[0]

@app.get("/bike/search")
def search_bike_products_by_config(model:str=Query(None, description="The model of the bike to search for", min_length=3, max_length=50),price:int=Query(None, description="The price of the bike to search for", gt=0),year:int=Query(None, description="The year of the bike to search for", gt=1900, lt=2100)):
    filtered_items = mockData
    if model:
        filtered_items = list(filter(lambda item: model.lower() in item.get("model").lower(),filtered_items))
    if price:
        filtered_items = list(filter(lambda item: item.get("price") == price, filtered_items))
    if year:
        filtered_items = list(filter(lambda item: item.get("year") == year, filtered_items))
    if not filtered_items:
        raise HTTPException(status_code=404, detail="No bike products match the search criteria")
    return filtered_items