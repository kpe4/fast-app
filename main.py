import os
import shutil
from fastapi import FastAPI, Request, Form, UploadFile, File, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
from services.redis_service import increment_visits, get_visits
app = FastAPI()
os.makedirs("static", exist_ok=True)
os.makedirs("uploads", exist_ok=True)

app.mount("/static", StaticFiles(directory="static"), name="static")
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")
templates = Jinja2Templates(directory="templates")

class Item(BaseModel):
    name: str
    description: str | None = None
    price: float
    tax: float | None = None

items_db: dict[int, dict] = {}
next_id = 1

@app.get("/", response_class=HTMLResponse)
async def root(request: Request):
    increment_visits()
    visits = get_visits()
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={"visits": visits}
    )

@app.post("/items/")
async def create_item(item: Item):
    global next_id
    items_db[next_id] = item.model_dump()
    next_id += 1
    return item

@app.get("/items/{item_id}")
async def read_item(item_id: int):
    if item_id not in items_db:
        raise HTTPException(status_code=404, detail="Item not found")
    return items_db[item_id]

@app.put("/items/{item_id}")
async def update_item(item_id: int, item: Item):
    if item_id not in items_db:
        raise HTTPException(status_code=404, detail="Item not found")
    items_db[item_id] = item.model_dump()
    return item

@app.delete("/items/{item_id}")
async def delete_item(item_id: int):
    if item_id not in items_db:
        raise HTTPException(status_code=404, detail="Item not found")
    del items_db[item_id]
    return {"message": "Item deleted"}

@app.get("/upload", response_class=HTMLResponse)
async def upload_page(request: Request):
    return templates.TemplateResponse(request=request, name="upload.html", context={})

@app.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    allowed = (".png", ".jpg", ".jpeg")
    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in allowed:
        raise HTTPException(status_code=400, detail="Only PNG and JPG allowed")

    file_path = os.path.join("uploads", file.filename)
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    return {"filename": file.filename, "url": f"/uploads/{file.filename}"}

@app.get("/")
async def root():
    return RedirectResponse(url="/items/")