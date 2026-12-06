from sqlalchemy.orm import Session
from app.db.models import User, PasswordResetToken
from app.schemas.userauth import RegisterUser

# get all users
def get_repo_all_users(db:Session):

    """This repo is used to get all users from database"""

    return db.query(User).all()



# post user
def create_user_repo(db:Session, user:User):

    """This repo is used to create user in database"""

    db.add(user)
    db.commit()
    db.refresh(user)
    return user

# get user by id
def get_repo_user_by_id(db:Session, id: int):

    """This repo is used to get user by id form database"""

    return db.query(User).filter(
        User.id == id
        ).first()


# update user repo
def update_user_repo(db:Session, existing_user:User, user:RegisterUser):

    """This repo is used to update user data"""

    existing_user.username = user.username
    existing_user.email = user.email

    db.commit()
    db.refresh(existing_user)
    return existing_user

def delete_user_repo(db:Session, existing_user:User):

    """This repo is used to delete user from database"""
    db.delete(existing_user)
    db.commit()


def get_user_by_email_repo(db:Session, email:str):

    """This repo is used to login user """

    return db.query(User).filter(
        User.email == email
        ).first()


def get_reset_token_repo(db:Session, token:str):

    """This repo is used to get reset token from database"""

    return db.query(PasswordResetToken).filter(
        PasswordResetToken.token_hash == token
    ).first()


def create_reset_token_repo(
        db:Session,
        user_id:int,
        token_hash:str,
        expires_at
        ):

    """This repo is used to create reset token in database"""

    reset_token = PasswordResetToken(
        token_hash=token_hash,
        user_id=user_id,
        expires_at=expires_at
    )

    db.add(reset_token)
    db.commit()
    db.refresh(reset_token)
    return reset_token


def delete_token(db:Session, token:PasswordResetToken):

    """This repo is used to delete token from database"""

    db.delete(token)
    db.commit()


def delete_previous_token_repo(db:Session,user_id:int):

    """This repo is used to delete previous token from database"""

    db.query(PasswordResetToken).filter(
        PasswordResetToken.user_id == user_id
    ).delete()
    db.commit()



def reset_password_repo(db:Session, email:str, password:str):

    """This repo is used to reset password validattion data"""

    return db.query(User).filter(
        User.email == email,
        User.password == password
    )

