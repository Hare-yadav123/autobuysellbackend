from fastapi.exceptions import HTTPException
from sqlalchemy.orm import Session
from app.schemas.userauth import UserLogin
from app.core.email import send_email
from datetime import datetime, timedelta,timezone
from app.core.security import hash_token, hash_password,verify_password,create_access_token,create_refresh_token
from app.repositories.user_repo import get_user_by_email_repo,create_reset_token_repo,get_reset_token_repo,delete_token,get_repo_user_by_id
import secrets

# login service==================================
def login_user_service(db:Session,loginuser:UserLogin):

    """This service is used to login user in database through repository layer"""

    user = get_user_by_email_repo(
        db,
        loginuser.email
        )

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )
    
    password = verify_password(
        loginuser.password,
        user.password
    )

    if not password:
        raise HTTPException(
            status_code=401,
            detail="Invalid password"
        )

    access_token = create_access_token(
        {
            "sub" :str(user.id)
        }
    )

    refresh_token = create_refresh_token({
        "sub" : str(user.id)
    })

    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer"
        }
        

# forgot password service==================================
def forgot_password_service(db:Session, email:str):

    """This service business logic is used to forgot password validattion data in database through repository layer"""

    useremail = get_user_by_email_repo(db,email)

    if useremail is None:
       return {"message": "User not found"}
    
    # token
    token = secrets.token_hex(32)
    # hash token
    token_hash = hash_token(token)
    # claculate expire date
    expire = datetime.now(timezone.utc) + timedelta(days=1)

    #  save token in repositoru
    create_reset_token_repo(
        db,
        useremail.id,
        token_hash,
        expire
        )

    send_link = f"http://localhost:3000/resetpassword/?token={token}"

    # send email
    send_email(
        useremail.email,
        "Password Reset",
        send_link
        )
    db.commit()
    return useremail


# reset password service==================================
def reset_password_service(db: Session, token: str, new_password: str):

    # Step 1
    token_hash = hash_token(token)

    # Step 2
    reset_token = get_reset_token_repo(db, token_hash)

    # Step 3
    if reset_token is None:
        raise HTTPException(
            status_code=400,
            detail="Invalid reset token"
        )

    # Step 4
    if reset_token.expires_at < datetime.now(timezone.utc):
        raise HTTPException(
            status_code=400,
            detail="Reset token expired"
        )

    # Step 5
    user = get_repo_user_by_id(db, reset_token.user_id)

    # Step 6
    user.password = hash_password(new_password)

    # Step 7
    delete_token(db, reset_token)

    # Step 8
    db.commit()