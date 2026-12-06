from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.services.broker_service import BrokerService


router = APIRouter()

@router.post("/createbroker")
async def create_broker_api(db: Session = Depends(get_db)):

    """This api is used to create order in database through service layer"""

    result = BrokerService(db)

    return {
        "data":result,
        "message":"call broker successfully",
        "status_code":status.HTTP_201_CREATED
    }




    