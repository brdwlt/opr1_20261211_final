import os
import secrets
import sqlite3
from contextlib import contextmanager,asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import RedirectResponse
from pydantic import BaseModel,HttpUrl

# путь к бд
def get_db_path():
  default_path=Path(__file__).parent / "data" / "shorturl.db"
  return Path(os.getenv("DB_PATH",str(default_path)))


#подключение
@contextmanager
def get_db():
    db_path = get_db_path()
    db_path.parent.mkdir(parents=True,exist_ok=True)

    conn=sqlite3.connect(db_path, timeout=10)
    conn.row_factory=sqlite3.Row
    try:
        with conn:
            yield conn
    finally:
        conn.close()

# таблица

def init_db():
  with get_db() as conn:
    conn.execute("""
            CREATE TABLE IF NOT EXISTS links (
                short_id TEXT PRIMARY KEY NOT NULL,
                full_url TEXT NOT NULL
            )
        """)



@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield

app=FastAPI(title="Short URL Service",version="1.0.0",
        lifespan=lifespan)

# модели
class URLCreate(BaseModel):
    url: HttpUrl

class URLStats(BaseModel):
  short_id: str
  full_url: str


class URLResponse(URLStats):
    short_url: str

# id ссылки
def generate_short_id():
  return secrets.token_hex(4)


@app.post("/shorten",response_model=URLResponse,status_code=201)
def shorten_url(data: URLCreate):
    full_url=str(data.url)
    base_url = os.getenv("BASE_URL",
                 "http://localhost:8001").rstrip("/")

    with get_db() as conn:
        # если id уже есть, пробуем еще
        for _ in range(10):
            short_id = generate_short_id()
            cursor=conn.execute(
                """
                INSERT OR IGNORE INTO links (short_id, full_url)
                VALUES (?, ?)
                """, (short_id,full_url))

            if cursor.rowcount==1:
                return URLResponse(short_id=short_id,
                    full_url=full_url,short_url=f"{base_url}/{short_id}")

    raise HTTPException(status_code=503,
          detail="Could not generate a unique short ID")

#ищем ссылку в базе
def find_url(short_id: str):
  with get_db() as conn:
    row=conn.execute("SELECT * FROM links WHERE short_id = ?",
        (short_id,)).fetchone()
  if row is None:
    raise HTTPException(status_code=404, detail="Short URL not found")

  return dict(row)



@app.get("/stats/{short_id}", response_model=URLStats)
def get_stats(short_id: str):
    return find_url(short_id)

# редирект
@app.get("/{short_id}",response_class=RedirectResponse,
         status_code=307)
def redirect_to_url(short_id: str):
  link = find_url(short_id)
  return RedirectResponse(url=link["full_url"],status_code=307)
