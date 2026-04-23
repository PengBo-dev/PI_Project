import logging
import sqlite3
import time
from pathlib import Path

import cv2
import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
)
logger = logging.getLogger(__name__)

BASE_DIR = Path(__file__).resolve().parent
VIDEO_PATH = BASE_DIR / "test.mp4"
DB_PATH = BASE_DIR / "face_history.db"

latest_recognition_data: dict = {}


def init_db() -> None:
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS recognition_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                confidence REAL NOT NULL,
                timestamp INTEGER NOT NULL
            )
            """
        )
        conn.commit()


app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

init_db()


class RecognitionData(BaseModel):
    name: str
    confidence: float
    timestamp: int


def mjpeg_frame_generator():
    cap = None
    try:
        while True:
            try:
                if not VIDEO_PATH.exists():
                    logger.error(
                        "test.mp4 不存在，无法读取视频流，请放置 test.mp4 文件（路径: %s）",
                        VIDEO_PATH,
                    )
                    if cap is not None:
                        cap.release()
                        cap = None
                    time.sleep(1.0)
                    continue

                if cap is None or not cap.isOpened():
                    cap = cv2.VideoCapture(str(VIDEO_PATH))

                ok, frame = cap.read()
                if not ok or frame is None:
                    if cap is not None:
                        cap.release()
                        cap = None
                    continue

                ok, buffer = cv2.imencode(".jpg", frame)
                if not ok:
                    continue

                jpg_bytes = buffer.tobytes()
                yield (
                    b"--frame\r\n"
                    b"Content-Type: image/jpeg\r\n\r\n" + jpg_bytes + b"\r\n"
                )

                time.sleep(0.03)
            except Exception:
                logger.exception("mjpeg_frame_generator 视频流处理异常，将重试")
                if cap is not None:
                    cap.release()
                    cap = None
                time.sleep(0.2)
    finally:
        if cap is not None:
            cap.release()


@app.get("/video_feed")
def video_feed():
    if not VIDEO_PATH.exists():
        logger.error(
            "test.mp4 不存在，拒绝推流并返回 404，请放置 test.mp4 文件（路径: %s）",
            VIDEO_PATH,
        )
        return JSONResponse(
            status_code=404,
            content={
                "error": "test.mp4 not found in project root",
                "expected_path": str(VIDEO_PATH),
            },
        )

    return StreamingResponse(
        mjpeg_frame_generator(),
        media_type="multipart/x-mixed-replace; boundary=frame",
    )


@app.post("/update_recognition")
def update_recognition(data: RecognitionData):
    global latest_recognition_data
    latest_recognition_data = data.model_dump()
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            "INSERT INTO recognition_history (name, confidence, timestamp) VALUES (?, ?, ?)",
            (data.name, data.confidence, data.timestamp),
        )
        conn.commit()
    return {"ok": True, "updated": latest_recognition_data}


@app.get("/get_results")
def get_results():
    return latest_recognition_data


@app.get("/get_history")
def get_history():
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        cur = conn.execute(
            """
            SELECT name, confidence, timestamp
            FROM recognition_history
            ORDER BY id DESC
            LIMIT 10
            """
        )
        rows = cur.fetchall()
    return [dict(row) for row in rows]


@app.get("/get_sensors")
def get_sensors():
    """环境传感器快照；树莓派接入后替换为真实读数。字段与前端 index.html 约定一致。"""
    return {
        "temperature_c": None,
        "humidity_pct": None,
        "light": None,
        "pir": None,
    }


app.mount(
    "/",
    StaticFiles(directory=str(BASE_DIR), html=True),
    name="static",
)

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8080)
