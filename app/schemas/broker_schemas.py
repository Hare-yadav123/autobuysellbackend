from pydantic import BaseModel,EmailStr,Field,ConfigDict
from typing import Optional
from datetime import datetime


class BrokerCreate(BaseModel):
    broker_name : str
    broker_user_id : str
    client_id : str
    access_token : str
    refresh_token : Optional[str]
    token_expiry : datetime


class BrokerUpdate(BaseModel):
    broker_name : Optional[str]
    broker_user_id : Optional[str]
    client_id : Optional[str]
    access_token : Optional[str]
    refresh_token : Optional[str]
    token_expiry : Optional[datetime]



class BrokerResponse(BaseModel):
    id : int
    name : str
    broker_user_id : str
    client_id : str
    access_token : str
    refresh_token : Optional[str]
    token_expiry : datetime
    is_active : bool
    last_connected_at : datetime
    created_at : datetime
    updated_at : datetime

    model_config = ConfigDict(from_attributes=True)


class BrokerTokenUpdate(BaseModel):
    acceass_token : str
    refresh_token : Optional[str]
    token_expiry : datetime


class BrokerStatusUpdate(BaseModel):
    is_active : bool


class BrokerConnectionUpdate(BaseModel):
    broker_name : str
    is_active : bool
    last_connected_at : datetime

    model_config = ConfigDict(from_attributes=True)