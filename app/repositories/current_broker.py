from fastapi import Depends, HTTPException, status
from sqlalchemy.orm import Session

# Apne project structure ke according paths adjust kar lein
from app.db.database import get_db 
from app.dashboard.auth import get_current_user # Jaha se current_user milta hai
from app.db.models import User, Broker
from app.repositories.broker_repo import get_broker_by_user_id # Aapka repo function

async def get_current_broker(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> Broker:
    """
    FastAPI Dependency to get the current user's connected broker.
    Raises 404 if no broker is linked to the user.
    """
    
    # Repo function call karke user ka broker fetch karein
    broker = get_broker_by_user_id(db=db, user_id=current_user.id)
    
    # Agar user ne abhi tak broker connect nahi kiya hai
    if not broker:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Broker not found. Please connect a broker account first."
        )
        
    # (Optional) Agar aap chahte hain ki order place karne se pehle 
    # check ho ki broker active hai ya nahi:
    if not getattr(broker, "is_active", True):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Broker connection is inactive or expired. Please re-authenticate."
        )
        
    return broker