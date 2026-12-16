from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel

app = FastAPI()
templates = Jinja2Templates(directory="templates")

class Item(BaseModel):
    name: str
    description: str | None = None
    price: float
    tax: float | None = None

class User(BaseModel):
    name: str
    items: list[Item] = []

fake_user = User(
    name="Алексей",
    items=[
        Item(name="Ноутбук", description="рабочий", price=75000.0, tax=0.2),
        Item(name="Мышь", description="беспроводная", price=2500.0, tax=0.1),
        Item(name="Клавиатура", description="механика", price=6000.0, tax=0.15),
    ]
)

@app.get("/", response_class=HTMLResponse)
async def root(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={"user": fake_user}
    )
@app.post("/items/")
async def create_item(item: Item):
    return item
@app.post("/users/")
async def create_user(user: User):
    return user