import time
from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session
from app.database import get_db
from app.serializers import api_success

router = APIRouter()
START_TIME = time.time()


@router.get("/health")
def health_check(db: Session = Depends(get_db)):
    database_status = "disconnected"
    try:
        db.execute(text("SELECT 1"))
        database_status = "connected"
    except Exception as err:
        print("Health DB error:", repr(err))
        database_status = "error"

    return api_success(
        {
            "status": "ok",
            "service": "BiteWise FastAPI",
            "version": "1.0.0",
            "database": database_status,
            "uptime": round(time.time() - START_TIME, 2),
        }
    )
