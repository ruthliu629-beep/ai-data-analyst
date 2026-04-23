from pydantic import BaseModel


class AuthProvider(BaseModel):
    name: str
    enabled: bool
    status: str


class AuthProvidersResponse(BaseModel):
    providers: list[AuthProvider]
