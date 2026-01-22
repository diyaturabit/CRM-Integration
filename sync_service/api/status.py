from fastapi import APIRouter

router=APIRouter()

@router.get("/status")
def checking():
    return {"status":"OK"}

