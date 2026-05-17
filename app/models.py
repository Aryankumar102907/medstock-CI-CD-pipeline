from pydantic import BaseModel

class MedicineInput(BaseModel):
    name: str
    batch_number: str
    quantity: int
    expiry_date: str  # Format: YYYY-MM-DD