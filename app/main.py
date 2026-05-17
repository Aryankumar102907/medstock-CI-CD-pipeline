from datetime import date, datetime
from app.models import MedicineInput
from app.database import get_connection, init_db
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException

@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield

app = FastAPI(title="MedStock API", lifespan=lifespan)


@app.get("/health")
def health_check():
    return {"status": "ok"}

@app.post("/medicine", status_code=201)
def add_medicine(medicine: MedicineInput):
    conn = get_connection()
    conn.execute(
        "INSERT INTO medicines (name, batch_number, quantity, expiry_date) VALUES (?, ?, ?, ?)",
        (medicine.name, medicine.batch_number, medicine.quantity, medicine.expiry_date)
    )
    conn.commit()
    conn.close()
    return {"message": "Medicine added successfully"}

@app.get("/medicines")
def get_medicines():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM medicines").fetchall()
    conn.close()
    return [dict(row) for row in rows]

@app.get("/alerts")
def get_alerts():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM medicines").fetchall()
    conn.close()

    today = date.today()
    critical, warning, safe = [], [], []

    for row in rows:
        medicine = dict(row)
        expiry = datetime.strptime(medicine["expiry_date"], "%Y-%m-%d").date()
        days_left = (expiry - today).days

        medicine["days_left"] = days_left

        if days_left < 0:
            medicine["status"] = "expired"
            critical.append(medicine)
        elif days_left <= 7:
            medicine["status"] = "critical"
            critical.append(medicine)
        elif days_left <= 30:
            medicine["status"] = "warning"
            warning.append(medicine)
        else:
            medicine["status"] = "safe"
            safe.append(medicine)

    return {
        "critical": critical,
        "warning": warning,
        "safe": safe
    }

@app.get("/waste-report")
def waste_report():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM medicines").fetchall()
    conn.close()

    today = date.today()
    expired = []

    for row in rows:
        medicine = dict(row)
        expiry = datetime.strptime(medicine["expiry_date"], "%Y-%m-%d").date()
        if expiry < today:
            medicine["days_expired"] = (today - expiry).days
            expired.append(medicine)

    return {
        "total_expired_items": len(expired),
        "expired_medicines": expired
    }