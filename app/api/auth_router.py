from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.schemas.userauth import RegisterUser, UserResponse, UserLogin,UpdateUser,ForgotPasswordRequest,ResetPasswordRequest
from app.services.auth_service import register_create,get_all_users,get_user_by_id,update_user_service,delete_user_service
from app.services.log_service import login_user_service,forgot_password_service,reset_password_service
from typing import List

router = APIRouter()

# get all user data api
@router.get(
    "/getusers",
    response_model=List[UserResponse]
)

def get_user_api(db: Session = Depends(get_db)):

    """This api is used to get all users from database through service layer"""

    result = get_all_users(db)

    return result


# get user data by id====================
@router.get(
    "/getuser/{user_id}",
    response_model=UserResponse
)
def get_user_by_id_api(user_id:int,db: Session = Depends(get_db)):

    """This api is used to get user by id from database throurgh service layer"""

    result = get_user_by_id(db,user_id)

    return {
        "data":result,
        "message":"data fetched successfully",
        "status_code":200
    }


# user registration api================
@router.post(
    "/register",
)

def create_user_api(user:RegisterUser,db: Session = Depends(get_db)):

    """This api is used to create user in database through service layer"""

    result = register_create(db,user)

    return {
        "data":result,
        "message":"user created successfully"
    }


# update api===============
@router.put(
    "/update/{user_id}",
)

def update_user_api(
    user_id:int, 
    user:UpdateUser,
    db:Session=Depends(get_db)
    ):

    """This api is used to update user data in database through service layer"""

    user = update_user_service(db,user_id,user)
    
    return {
        "data":user,
        "message":"data updated successfully"
    }


# delete api=========================
@router.delete(
    "/delete/{user_id}"
)
def delete_user_api(user_id:int,db:Session=Depends(get_db)):

    delete_user = delete_user_service(db,user_id)

    return {
        "message":"user deleted successfully"
    }



# user login api==================================
@router.post(
    "/login"
)
def login_user_api(user:UserLogin, db:Session=Depends(get_db)):

    """This api is used to login user in database through service layer"""

    if user is None:
        raise HTTPException(
            status_code=400,
            detail="Enter valied data"
        )
    
    login = login_user_service(db,user)

    return {
        "data":login,
        "message":"user logged in successfully"
    }


# forgot password api=========================
@router.post(
    "/forgotpassword"
)
def forgot_password_api(request:ForgotPasswordRequest,db:Session=Depends(get_db)):

    """This api is used to forgot password validattion data in database through service layer"""

    result = forgot_password_service(db,request.email)

    
    return {
        "data":result,
        "message":"password link send on your registered email address"
    }


# reset password api=========================
@router.post(
    "/resetpassword"
)
def reset_password_api(request:ResetPasswordRequest,db:Session=Depends(get_db)):

    """This api is used to reset password validattion data in database through service layer"""

    result = reset_password_service(db,request.token,request.new_password)

    
    return {
        "data":result,
        "message":"password reset successfully"
    }