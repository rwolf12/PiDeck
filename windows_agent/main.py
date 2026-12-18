import os
from fastapi import FastAPI, Depends, Header, HTTPException

app = FastAPI()

TOKEN = os.environ.get("PIDECK_TOKEN")

@app.get("/ping")
def ping():
    return {"status": "OK"}
@app.post("/audio/volume/up")
def volume_up():
    return {"status": "OK"}