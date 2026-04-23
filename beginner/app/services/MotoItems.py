import json
from pathlib import Path
from typing import List, Dict
from fastapi import HTTPException


DATA_FILE = Path(__file__).parent.parent / "data" / "MotoData.json"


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
    
    
def getMotoItems() -> List[Dict]:
    return loadData()