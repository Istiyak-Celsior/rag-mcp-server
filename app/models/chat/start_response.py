from pydantic import BaseModel


class StartResponse(BaseModel):
    user_id: str
    message: str


class RaiseRequest(BaseModel):
    user_id: str
    query: str    