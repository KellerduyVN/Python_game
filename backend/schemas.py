from pydantic import BaseModel, EmailStr, Field


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=12, max_length=128)
    display_name: str = Field(min_length=2, max_length=48)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)


class SessionCreate(BaseModel):
    campaign_id: str = Field(min_length=2, max_length=48)


class DecisionRequest(BaseModel):
    choice_id: str = Field(min_length=3, max_length=96)
