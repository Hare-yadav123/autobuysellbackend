from sqlalchemy.orm import Session
from app.db.models import User
from fastapi import HTTPException
from app.schemas.userauth import RegisterUser,UpdateUser
from app.core.security import hash_password
from app.repositories.user_repo import get_repo_all_users, get_repo_user_by_id, create_user_repo , get_user_by_email_repo,update_user_repo,delete_user_repo

# get all data

def get_all_users(db:Session):

    """This service is used to get all users from database through repository layer"""

    users = get_repo_all_users(db)
    if  users is None:

        raise HTTPException(
            status_code=404,
            detail="Users not found"
        )
    
    return users


# create user data in service layer==================================
def register_create(db:Session, user: RegisterUser):

    """This service is used to create user in database through repository layer"""

    existing_user = get_user_by_email_repo(db,user.email)

    if existing_user is not None:
        raise HTTPException(
            status_code=400,
            detail="Email already exists"
        )

    new_user = User(
        username=user.username,
        email=user.email,
        password=hash_password(user.password)
    )

    return create_user_repo(db,new_user)


# get data by id=====================================
def get_user_by_id(db: Session,user_id:int): 

    """This service is used to get user by id from database through repository layer"""

    existing = get_repo_user_by_id(
        db,
        user_id
        )
    
    if existing is None:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )
    
    return existing


# update user service ==================================
def update_user_service(
        db:Session,
        user_id:int, 
        user:UpdateUser
        ):

    """This service is used to update user data in database through repository layer"""

    existing_user = get_repo_user_by_id(db,user_id)   

    if  existing_user is None:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )
    
    return update_user_repo(db,existing_user,user)


# delete service==================================
def delete_user_service(db:Session,user_id:int):

    """This service is used to delete user data in database through repository layer"""

    user = get_repo_user_by_id(db,user_id)
    if user is None:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )
    delete_user_repo(db,user)
