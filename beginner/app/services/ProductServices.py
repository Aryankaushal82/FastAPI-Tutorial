import json
from pathlib import Path
from typing import List, Dict
from fastapi import HTTPException


DATA_FILE = Path(__file__).parent.parent / "data" / "dummy.json"


def loadData() -> List[Dict]:
    if not DATA_FILE.exists():
        raise HTTPException(status_code=404, detail="Data file not found")

    try:
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    except json.JSONDecodeError:
        raise HTTPException(status_code=500, detail="Invalid JSON format")
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Unexpected error: {str(e)}")


def save_product(product:List[dict])->None:
    try:
        with open(DATA_FILE,'w',encoding='utf-8') as f:
            json.dump(product,f,indent=2,ensure_ascii=False)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to save product: {str(e)}")



def getAllProducts() -> List[Dict]:
    return loadData()

def add_product(product:Dict)->Dict:
    products = getAllProducts()
    checkForSameSku = list(filter(lambda p:p.get("sku") == product.get("sku"), products))
    if checkForSameSku:
        raise HTTPException(status_code=400, detail="Product with same SKU already exists")
    products.append(product)
    save_product(products)
    return product


def remove_product(id:str)->None:
    products = getAllProducts()
    for idx,p in enumerate(products):
        if p.get("id") == id:
            del products[idx]
            save_product(products)
            return


def change_product(product_id:str,update_data:Dict):
    products = getAllProducts()
    for idx,p in enumerate(products):
        if p.get("id") == product_id:
            for key,value in update_data.items():
                if value is None:
                    continue
                if isinstance(value,dict) and isinstance(p.get(key),dict):
                    p[key].update(value)
                else:
                    p[key] = value
            products[idx] = p
    save_product(products)
            