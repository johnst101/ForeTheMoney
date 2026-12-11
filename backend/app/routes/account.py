from fastapi import APIRouter

account_router = APIRouter(prefix="/account", tags=["account"])

@account_router.get("/")
async def get_account():
    return {"message": "Account details"}
