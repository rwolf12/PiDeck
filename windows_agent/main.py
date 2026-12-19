import os
import secrets
from fastapi import FastAPI, Depends, Header, HTTPException

app = FastAPI()

TOKEN = os.environ.get("PIDECK_TOKEN","").strip()
if not TOKEN:
    raise RuntimeError("PIDECK_TOKEN is not set")

def require_token(authorization: str = Header(None)):
    if not authorization or not secrets.compare_digest(authorization, f"Bearer {TOKEN}"):
        raise HTTPException(
            status_code=401,
            detail="Unauthorized",
            headers={"WWW-Authenticate": "Bearer"},
        )
    

@app.get("/ping")
def ping():
    return {"status": "OK"}


@app.post("/audio/volume/up", dependencies=[Depends(require_token)])
def volume_up():
    print("volume up")
    return {"status": "OK"}
    