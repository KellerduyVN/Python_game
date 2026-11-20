from pydantic import AliasChoices, BaseModel, EmailStr, Field


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=12, max_length=128)
    display_name: str = Field(min_length=2, max_length=48, validation_alias=AliasChoices("display_name", "username"))

    @property
    def username(self) -> str:
        return self.display_name


class LoginRequest(BaseModel):
    username_or_email: str = Field(min_length=1, max_length=254, validation_alias=AliasChoices("email", "username", "username_or_email"))
    password: str = Field(min_length=1, max_length=128)

    @property
    def email(self) -> str:
        return self.username_or_email


class SessionCreate(BaseModel):
    campaign_id: str = Field(min_length=2, max_length=48)


class DecisionRequest(BaseModel):
    choice_id: str = Field(min_length=3, max_length=96)
