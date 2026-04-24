from fastapi import FastAPI, HTTPException, Query, Path
from app.services.MotoItems import getMotoItems

app = FastAPI()

@app.get("/")
def read_root():
    return {"Hello": "World"}

# params way
@app.get("/items/{id}")
def get_products(id:int):
    products = ["apple", "banana", "orange"]
    return products[id] if id<len(products) else HTTPException(status_code=404,detail="Item not Found")


@app.get("/motoitems")
def get_moto_items():
    items = getMotoItems()
    return items


# query params way
@app.get("/search_products")
def search_products_by_filter(moto:str = Query(default=None, min_length=3, max_length=50, regex="^[a-zA-Z0-9 ]+$", description=
    "Search query for products. Must be between 3 and 50 characters, and can only contain letters, numbers, and spaces."),
    sort_by_mpg:bool = Query(default=False, description="Whether to order the results by MPG. Default is False."),
    order:str = Query(default="asc", regex="^(asc|desc)$", description="Order of the results. Can be 'asc' for ascending or 'desc' for descending. Default is 'asc'."),
    limit:int = Query(default=10, ge=1, le=100, description="Maximum number of results to return. Must be between 1 and 100. Default is 10."),
    offset:int = Query(default=0, ge=0, description="Number of results to skip before starting to collect the result set. Must be 0 or greater. Default is 0.")):
    items = getMotoItems()
    moto = moto.strip() if moto else None
    if not moto:        
        raise HTTPException(status_code=400, detail="Query parameter 'moto' is required")
    if not items:
        raise HTTPException(status_code=404, detail="No items found")
    filtered_items = list(filter(lambda item: moto.lower() in item.get("model").lower(), items))
    if not filtered_items:
        raise HTTPException(status_code=404, detail="No items match the search query")
    if sort_by_mpg:
        reversed = order == "desc"
        filtered_items = sorted(filtered_items,key=lambda x : x.get("mpg",0),reverse=reversed)
    if limit:
        offset = offset if offset < len(filtered_items) else 0
        filtered_items = filtered_items[offset:offset+limit]
    return filtered_items

@app.get("/product/{id}")
def get_product_by_id(id:str = Path(...,min_length=36,max_length=36,description="uuid of the product",example="daef-fewfdscs-sare3rde-333efw")):
    items = getMotoItems()
    if not items:
        raise HTTPException(status_code=404, detail="No items found")
    item = next((item for item in items if item.get("id") == id), None)
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    return item
    
    