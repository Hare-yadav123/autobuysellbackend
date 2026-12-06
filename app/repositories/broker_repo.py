from sqlalchemy.orm import Session
from app.db.models import Broker

# create_broker()
def create_broker(db:Session, broker:Broker):

    """This repo is used to create broker in database"""

    db.add(broker)
    db.commit()
    db.refresh(broker)
    return broker

# get_broker_by_user()
def get_broker_by_user_id(db:Session, user_id:int):

    """This repo is used to get broker by user from database"""

    return db.query(Broker).filter(Broker.user_id == user_id).first()

# get_broker_by_name()
def get_broker_by_name(db:Session, broker_name:str):

    """This repo is used to get broker by name from database"""

    return db.query(Broker).filter(
        Broker.broker_name == broker_name
        ).first()

# update_tokens()
def update_tokens(db:Session, broker:Broker, access_token:str, refresh_token:str,token_expiry):

    """This repo is used to update tokens in database"""
    broker.access_token = access_token
    broker.refresh_token = refresh_token
    broker.token_expiry = token_expiry
    db.commit()
    db.refresh(broker)
    return broker

# update_connection_status()
def update_connection_status(db:Session, broker:Broker, is_active:bool):

    """This repo is used to update connection status"""

    broker.is_active = is_active
    db.commit()
    db.refresh(broker)
    return broker

# delete_broker()

def delete_broker(db:Session, broker:Broker):

    """This repo is used to delete broker from database"""

    db.delete(broker)
    db.commit()