import os
import sqlite3
from contextlib import contextmanager,asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException,Response
from pydantic import BaseModel,Field

# путь к бд
def get_db_path():
  default_path=Path(__file__).parent / "data" / "todo.db"
  return Path(os.getenv("DB_PATH",str(default_path)))

@contextmanager
def get_db():
    db_path = get_db_path()
    db_path.parent.mkdir(parents=True,exist_ok=True)
    conn=sqlite3.connect(db_path, timeout=10)
    conn.row_factory = sqlite3.Row
    try:
        with conn:
            yield conn
    finally:
        conn.close()



# создаем таблицу
def init_db():
  with get_db() as conn:
    conn.execute("""
            CREATE TABLE IF NOT EXISTS items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT,
                completed INTEGER NOT NULL DEFAULT 0
            )
        """)

@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield

app=FastAPI(title="ToDo Service", version="1.0.0",
       lifespan=lifespan)


class ItemCreate(BaseModel):
    title: str=Field(min_length=1,max_length=200)
    description: str | None=None
    completed: bool = False

class Item(ItemCreate):
  id: int


# добавление задачи
@app.post("/items",response_model=Item, status_code=201)
def create_item(item: ItemCreate):
    with get_db() as conn:
        cursor=conn.execute("""
            INSERT INTO items (title, description, completed)
            VALUES (?, ?, ?)
            """, (item.title,item.description,
                  int(item.completed)))
        item_id = cursor.lastrowid
    return Item(id=item_id,**item.model_dump())

@app.get("/items", response_model=list[Item])
def get_items():
  with get_db() as conn:
    rows=conn.execute("SELECT * FROM items ORDER BY id").fetchall()
  # делаем список
  items = []
  for row in rows:
    items.append(dict(row))
  return items



@app.get("/items/{item_id}",response_model=Item)
def get_item(item_id: int):
    with get_db() as conn:
        row = conn.execute("SELECT * FROM items WHERE id = ?",
            (item_id,)).fetchone()

    if row is None:
        raise HTTPException(status_code=404,detail="Item not found")
    return dict(row)

# обновить
@app.put("/items/{item_id}", response_model=Item)
def update_item(item_id: int,item: ItemCreate):
  with get_db() as conn:
    cursor = conn.execute(
        """
            UPDATE items
            SET title = ?, description = ?, completed = ?
            WHERE id = ?
            """,
        (item.title, item.description,int(item.completed),
         item_id))
    if cursor.rowcount==0:
      raise HTTPException(status_code=404,
              detail="Item not found")
  return Item(id=item_id, **item.model_dump())


# Удаление задачи
@app.delete("/items/{item_id}",status_code=204)
def delete_item(item_id: int):
    with get_db() as conn:
        cursor=conn.execute(
          "DELETE FROM items WHERE id = ?", (item_id,)
          )
        if cursor.rowcount == 0:
            raise HTTPException(status_code=404,detail="Item not found")

    return Response(status_code=204)
