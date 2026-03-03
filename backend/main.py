from fastapi import FastAPI, UploadFile, File, Form, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse
from transformers import pipeline
import whisper
import shutil
import os
import uuid
from datetime import datetime
from dotenv import load_dotenv

# ✅ Correct package imports
from backend.database import get_db, init_db
from backend.models import UserRegister, UserLogin, TokenResponse
from backend.auth import (
    hash_password,
    verify_password,
    create_access_token,
    get_current_user
)
from backend.logger import log_info, log_error

# ================= LOAD ENV =================
load_dotenv()

app = FastAPI(title="AI Meeting Summarizer")

# ================= CORS =================
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # temporarily open for testing
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ================= SERVE FRONTEND =================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FRONTEND_DIR = os.path.join(BASE_DIR, "..", "frontend")

app.mount("/ui", StaticFiles(directory=FRONTEND_DIR, html=True), name="frontend")

@app.get("/")
def root():
    return RedirectResponse(url="/ui/index.html")

# ================= INIT DATABASE =================
init_db()

# ================= LOAD AI MODELS =================
log_info("Loading AI models...")
whisper_model = whisper.load_model("base")
summarizer = pipeline("summarization", model="facebook/bart-large-cnn")
log_info("Models loaded successfully")

# =====================================================
#                     AUTH APIs
# =====================================================

@app.post("/register")
def register(user: UserRegister):

    conn = get_db()
    try:
        cur = conn.cursor()

        cur.execute("SELECT * FROM users WHERE email=?", (user.email,))
        if cur.fetchone():
            raise HTTPException(status_code=400, detail="User already exists")

        hashed_password = hash_password(user.password)

        cur.execute(
            "INSERT INTO users (email, password, role, created_at) VALUES (?, ?, ?, ?)",
            (user.email, hashed_password, "user", datetime.utcnow().isoformat())
        )

        conn.commit()
        log_info(f"User registered: {user.email}")
        return {"message": "Registered successfully"}

    finally:
        conn.close()


@app.post("/login", response_model=TokenResponse)
def login(user: UserLogin):

    conn = get_db()
    try:
        cur = conn.cursor()

        cur.execute("SELECT * FROM users WHERE email=?", (user.email,))
        db_user = cur.fetchone()

        if not db_user:
            raise HTTPException(status_code=401, detail="Invalid credentials")

        if not verify_password(user.password, db_user["password"]):
            raise HTTPException(status_code=401, detail="Invalid credentials")

        access_token = create_access_token({
            "sub": db_user["email"],
            "role": db_user["role"]
        })

        log_info(f"User logged in: {db_user['email']}")

        return {
            "access_token": access_token,
            "token_type": "bearer",
            "role": db_user["role"]
        }

    finally:
        conn.close()


# =====================================================
#               SUMMARIZE (PROTECTED)
# =====================================================

@app.post("/summarize/")
async def summarize(
    file: UploadFile = File(...),
    language: str = Form("en"),
    current_user: dict = Depends(get_current_user)
):

    temp_file = f"temp_{uuid.uuid4()}.wav"

    try:
        with open(temp_file, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        result = whisper_model.transcribe(temp_file, language=language)
        transcript = result["text"].strip()

        if not transcript:
            raise HTTPException(status_code=400, detail="No speech detected")

        transcript = transcript[:4000]

        summary = summarizer(
            transcript,
            max_length=130,
            min_length=40,
            do_sample=False
        )[0]["summary_text"]

        conn = get_db()
        try:
            cur = conn.cursor()
            cur.execute(
                """INSERT INTO meetings 
                   (user_email, transcript, summary, language, created_at)
                   VALUES (?, ?, ?, ?, ?)""",
                (
                    current_user["email"],
                    transcript,
                    summary,
                    result.get("language", "unknown"),
                    datetime.utcnow().isoformat()
                )
            )
            conn.commit()
        finally:
            conn.close()

        log_info(f"Meeting summarized for {current_user['email']}")

        return {
            "transcript": transcript,
            "summary": summary,
            "language": result.get("language", "unknown")
        }

    except HTTPException:
        raise
    except Exception as e:
        log_error(str(e))
        raise HTTPException(status_code=500, detail="Internal server error")

    finally:
        if os.path.exists(temp_file):
            os.remove(temp_file)


# =====================================================
#                  ADMIN APIs
# =====================================================

@app.get("/admin/users")
def get_all_users(current_user: dict = Depends(get_current_user)):

    if current_user["role"] != "admin":
        raise HTTPException(status_code=403, detail="Not authorized")

    conn = get_db()
    try:
        cur = conn.cursor()
        cur.execute("SELECT email, role, created_at FROM users")
        users = cur.fetchall()
        return [dict(user) for user in users]

    finally:
        conn.close()