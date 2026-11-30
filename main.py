import os
import re
import json
import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path
import webbrowser
import threading
import uvicorn
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel


def setup_logging() -> logging.Logger:
    log_dir = Path("logs")
    log_dir.mkdir(exist_ok=True)

    logger = logging.getLogger("kga")
    logger.setLevel(logging.DEBUG)
    if logger.handlers:
        return logger

    formatter = logging.Formatter(
        fmt="%(asctime)s | %(levelname)-8s | %(name)s:%(lineno)d | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)

    file_handler = RotatingFileHandler(
        log_dir / "kga.log",
        maxBytes=2 * 1024 * 1024,
        backupCount=3,
        encoding="utf-8",
    )
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(formatter)

    logger.addHandler(console_handler)
    logger.addHandler(file_handler)
    return logger


logger = setup_logging()
app = FastAPI()

os.makedirs("static", exist_ok=True)
os.makedirs("templates", exist_ok=True)
app.mount("/static", StaticFiles(directory="static"), name="static")

SAVE_FILE = "kg_save.json"


class ProgressRequest(BaseModel):
    current_mod_idx: int


@app.get("/", response_class=HTMLResponse)
async def serve_ui():
    index_path = Path("templates/index.html")
    if not index_path.exists():
        logger.error("Missing UI file: %s", index_path.resolve())
        raise HTTPException(status_code=500, detail="templates/index.html not found")

    logger.debug("Serving UI from %s", index_path)
    return HTMLResponse(
        content=index_path.read_text(encoding="utf-8"),
        headers={"Cache-Control": "no-store"},
    )


@app.get("/api/modules")
async def get_modules():
    mod_path = Path("MODULES.json")
    if not mod_path.exists():
        logger.warning("MODULES.json not found at %s", mod_path.resolve())
        return []

    raw = mod_path.read_text(encoding="utf-8").strip()
    raw = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw, flags=re.IGNORECASE).strip()

    try:
        data = json.loads(raw)
    except json.JSONDecodeError as e:
        logger.exception("Failed to parse MODULES.json")
        raise HTTPException(
            status_code=500,
            detail=f"Invalid MODULES.json at line {e.lineno}, col {e.colno}: {e.msg}",
        )

    modules = data if isinstance(data, list) else data.get("modules", [])
    logger.info("Loaded %d module(s) from MODULES.json", len(modules))
    return modules


@app.get("/api/progress")
async def get_progress():
    if os.path.exists(SAVE_FILE):
        try:
            with open(SAVE_FILE, "r", encoding="utf-8") as f:
                progress = json.load(f)
            logger.debug("Loaded progress: %s", progress)
            return progress
        except Exception:
            logger.exception("Corrupted save file %s; falling back to module 0", SAVE_FILE)
    return {"current_mod_idx": 0}


@app.post("/api/progress")
async def save_progress(req: ProgressRequest):
    with open(SAVE_FILE, "w", encoding="utf-8") as f:
        json.dump({"current_mod_idx": req.current_mod_idx}, f, indent=4)
    logger.info("Saved progress: current_mod_idx=%d", req.current_mod_idx)
    return {"status": "saved"}


if __name__ == "__main__":
    logger.info("Starting KGA server on http://127.0.0.1:8000")
    threading.Timer(1.5, lambda: webbrowser.open("http://127.0.0.1:8000")).start()
    uvicorn.run(app, host="127.0.0.1", port=8000)