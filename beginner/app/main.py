from fastapi import FastAPI, HTTPException, Query, Path
from app.services.MotoItems import getMotoItems
from app.services.ProductServices import change_product, getAllProducts,add_product,remove_product,change_product
from app.schemas.Product import Product, ProductUpdate
from fastapi.responses import JSONResponse

from uuid import UUID ,uuid4
from datetime import datetime
from app.data.mockdata import data as mockData

app = FastAPI()

@app.get("/")
def read_root():
    return {"Hello": "World"}

# params way
@app.get("/items/{id}")
def get_products(id:int):
    products = ["apple", "banana", "orange"]
    return products[id] if id<len(products) else HTTPException(status_code=404,detail="Item not Found")


@app.get("/motoitems",response_model=list[dict])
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
def get_product_by_id(id:str = Path(...,min_length=36,max_length=36,description="uuid of the product",example="daef-fewfdscs-sare3rde-333efw")): # ... (ellipsis) means the path parameter is required
    items = getMotoItems()
    if not items:
        raise HTTPException(status_code=404, detail="No items found")
    item = next((item for item in items if item.get("id") == id), None)
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    return item
    


# Pydantic Validation usage
    
@app.post("/create_product")
def create_product(product:Product):
    product_dict = product.model_dump(mode="json")
    product_dict["id"] = str(uuid4())
    product_dict["created_at"] = datetime.now().isoformat()+"Z"
    try:
        add_product(product_dict)
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=f"Failed to create product: {str(ve)}")
    
    return {
        "status_code": 201,
        "message": "Product created successfully",
    }

@app.delete("/delete_product/{id}")
def delete_product(id:UUID = Path(...,min_length=36,max_length=36,description="uuid of the product",example="daef-fewfdscs-sare3rde-333efw")):
    try:
        remove_product(str(id))
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=f"Failed to delete product: {str(ve)}")
    # usage of json reponses
    return JSONResponse(
        status_code=200,
        content={
            "message": "Product deleted successfully"
        }
    )

@app.put("/update_product/{id}",response_model=dict)  #response_model is used to specify the type of response data, it will automatically convert the response to the specified type and also validate it. FastAPI is designed to handle this conversion automatically for you. When you specify a response_model, FastAPI uses Pydantic behind the scenes to serialize your return value into the format specified in your model.
def update_product(update_data:ProductUpdate,id:UUID = Path(...,description="uuid of the product",example="daef-fewfdscs-sare3rde-333efw")):
    try:
        change_product(str(id),update_data.model_dump(mode="json"))
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=f"Failed to update product: {str(ve)}")
    return JSONResponse(
        status_code=200,
        content={
            "message": "Product updated successfully"
        }
    )
    
# Dependency injection (DI) is a design pattern where an object or function receives its required dependencies from an external source rather than creating them itself. This promotes loose coupling and makes code easier to test and maintain.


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