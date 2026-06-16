from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure
from pydantic import BaseModel
from typing import List, Optional
import os
from datetime import datetime

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

MONGO_URL = os.environ.get("MONGO_URL")
client = MongoClient(MONGO_URL)
db = client["grooming_lounge"]
bills_col = db["bills"]

class BillItem(BaseModel):
    id: str
    name: str
    price: float
    qty: int
    vat: float
    type: str

class Bill(BaseModel):
    id: str
    bill_number: str
    customer_name: Optional[str] = ""
    payment_method: str
    items: List[BillItem]
    subtotal: float
    total_vat: float
    vat5: float
    vat19: float
    discount: float
    grand_total: float
    created_at: str

@app.get("/")
def root():
    return {"status": "ok", "service": "Grooming Lounge POS"}

@app.get("/bills")
def get_bills():
    bills = list(bills_col.find({}, {"_id": 0}).sort("created_at", -1).limit(500))
    return bills

@app.post("/bills")
def save_bill(bill: Bill):
    existing = bills_col.find_one({"id": bill.id})
    if existing:
        raise HTTPException(status_code=409, detail="Bill already exists")
    bills_col.insert_one(bill.dict())
    return {"success": True, "bill_number": bill.bill_number}

@app.delete("/bills")
def clear_bills():
    result = bills_col.delete_many({})
    return {"deleted": result.deleted_count}
