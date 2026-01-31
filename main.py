# from fastapi import FastAPI
# app= FastAPI()
# @app.get("/")
# def home():
#      return {"status": "working"}
from fastapi import FastAPI, Form, Request 
from fastapi.responses import HTMLResponse, RedirectResponse 
from fastapi.templating import Jinja2Templates 
import sqlite3
app = FastAPI()
templates = Jinja2Templates(directory="templates") # ----- DATABASE ----- 
conn = sqlite3.connect("data.db", check_same_thread=False)
cur = conn.cursor() 
cur.execute(""" CREATE TABLE IF NOT EXISTS users ( id INTEGER PRIMARY KEY AUTOINCREMENT, email TEXT, password TEXT ) """) 
cur.execute(""" CREATE TABLE IF NOT EXISTS notes ( id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT, content TEXT ) """) 
conn.commit() # ----- LOGIN PAGE ----- 
@app.get("/", response_class=HTMLResponse) 
def login_page(request: Request): # ✅ request added 
     return templates.TemplateResponse( "login.html", {"request": request} )
@app.post("/login") 
def login(email: str = Form(...), password: str = Form(...)):
      cur.execute( "SELECT * FROM users WHERE email=? AND password=?", (email, password) )
      user = cur.fetchone() 
      if user: 
          return RedirectResponse("/home", status_code=302) 
      return {"error": "Invalid login"} # ----- SIGNUP PAGE ----- 
@app.get("/signup", response_class=HTMLResponse) 
def signup_page(request: Request): # ✅ request added
     return templates.TemplateResponse( "signup.html", {"request": request} ) 
# ----- SIGNUP -----
@app.post("/signup") 
def signup(email: str = Form(...), password: str = Form(...)):
          cur.execute( "INSERT INTO users(email,password) VALUES (?,?)", (email, password)
                       )
          conn.commit()
          return RedirectResponse("/", status_code=302)
@app.get("/home", response_class=HTMLResponse) 
def home(request: Request): # ✅ request added 
     cur.execute("SELECT * FROM notes")
     notes = cur.fetchall()
     return templates.TemplateResponse( "home.html", {"request": request, "notes": notes} )
@app.post("/add")
def add(title: str = Form(...), content: str = Form(...)): 
     cur.execute( "INSERT INTO notes(title,content) VALUES (?,?)", (title, content) )
     conn.commit()
     conn.close()
     return RedirectResponse("/home", status_code=302)
@app.post("/update/{id}")
def update(id: int, title: str = Form(...),  content: str= Form(...)):
      conn.get_db()
      conn.execute("UPDATE notes SET title= ?, content= ? WHERE id= ?", (title, content, id))
      conn.commit()
      conn.close()
      return RedirectResponse("/home", status_code= 303)
@app.get("/delete/{id}") 
def delete(id: int):
      cur.execute("DELETE FROM notes WHERE id=?", (id,)) 
      conn.commit() 
      conn.close()
      return RedirectResponse("/home", status_code=302)
      