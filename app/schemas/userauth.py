from pydantic import BaseModel, EmailStr

class RegisterUser(BaseModel):
    username : str
    email : EmailStr
    password : str


class UserResponse(BaseModel):
    id: int
    username: str
    email: EmailStr
    
    class Config:
        from_attributes = True
    
class UpdateUser(BaseModel):
    username : str
    email : EmailStr
    

class ForgotPasswordRequest(BaseModel):
    email : EmailStr

    class Config:
        from_attributes = True

class ResetPasswordRequest(BaseModel):
    token : str
    new_password : str

    class Config:
        from_attributes = True


class UserLogin(BaseModel):
    email : EmailStr
    password : str
    
    class Config:
        from_attributes = True

class TokenData(BaseModel):
    id : int