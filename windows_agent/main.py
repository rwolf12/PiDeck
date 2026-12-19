import os
import secrets
import json
import subprocess
import shutil
from pathlib import Path
from fastapi import FastAPI, Depends, Header, HTTPException

app = FastAPI()

TOKEN = os.environ.get("PIDECK_TOKEN","").strip()
if not TOKEN:
    raise RuntimeError("PIDECK_TOKEN is not set")

config_path = Path(__file__).parent / "apps.json"

try:
    with open(config_path, "r") as config_file:
        config = json.load(config_file)
except FileNotFoundError:
    raise RuntimeError("apps.json not found - copy apps.example.json to apps.json")
except json.JSONDecodeError as error:
    raise RuntimeError(f"apps.json is not valid JSON: {error}")

if not config:
    raise RuntimeError("app.json is empty")

for name,entry in config.items():
    path = os.path.expandvars(entry["path"])
    if not shutil.which(path):
        print(f"WARNING: '{name}' not found at {path} - check apps.json")

def require_token(authorization: str = Header(None)):
    if not authorization or not secrets.compare_digest(authorization, f"Bearer {TOKEN}"):
        raise HTTPException(
            status_code=401,
            detail="Unauthorized",
            headers={"WWW-Authenticate": "Bearer"},
        )
    

@app.get("/ping")
def ping():
    return {"status": "ok"}

@app.post("/audio/volume/up", dependencies=[Depends(require_token)])
def volume_up():
    print("volume up")
    return {"status": "ok"}

@app.post("/apps/{app_name}", dependencies=[Depends(require_token)])
def launch_app(app_name: str):
    if app_name in config:
        try:
            entry = config[app_name]
            path = os.path.expandvars(entry["path"])
            args = entry.get("args", [])
            subprocess.Popen([path, *args])
            return {"status": "ok"}
        except OSError as error:
            print(f"Failed to launch {app_name}: {error}")   # real details stay on the agent
            raise HTTPException(status_code=500, detail="App failed to launch")
    else:
        raise HTTPException(status_code=404, detail="Unknown app")