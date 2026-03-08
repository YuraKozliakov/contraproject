from fastapi import FastAPI, UploadFile, Form, File
from fastapi.middleware.cors import CORSMiddleware
import pandas as pd
from pydantic import BaseModel


app = FastAPI()

# Без этого блока Vue не сможет получить данные!
origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins, # Разрешаем доступ этим адресам
    allow_credentials=True,
    allow_methods=["*"], # Разрешаем все методы (GET, POST и т.д.)
    allow_headers=["*"], # Разрешаем любые заголовки
)


def get_next_id():
    file_path = 'frontend/products.csv'
    # Проверяем физическое наличие файла и его размер
    if os.path.isfile(file_path) and os.path.getsize(file_path) > 0:
        df = pd.read_csv(file_path)
        # Проверяем, есть ли в таблице хотя бы одна строка данных
        if not df.empty and 'id' in df.columns:
            # Превращаем в числа, чтобы избежать ошибок с текстом
            max_val = pd.to_numeric(df['id'], errors='coerce').max()
            # Если после конвертации получили число — прибавляем 1
            if pd.notna(max_val):
                return int(max_val + 1)
    
    # Если файл пустой, не существует или в нем нет id — начинаем с 1
    return 1
class Achievement(BaseModel):
    login: str
    password: str

@app.post("/login")
def login(item: Achievement):
    df = pd.read_csv('datas.csv')
    user_match = df[(df['login'] == item.login) & (df['password'] == item.password)]
    
    if not user_match.empty:
        return {'status': 'true'}
    
    else:
        return {'status': 'false'}
        
class SingIn(BaseModel):
    login: str
    password: str
    
@app.post('/singin')
def singin(item: SingIn):
    df = pd.read_csv('datas.csv')
    
    if item.login in df['login'].values:
        return {'status': 'false'}
    else:
        df.loc[len(df)] = [1, item.login, item.password]
        df.to_csv('datas.csv', index=False)
        return {'status': 'success'}
    
    
class Admin(BaseModel):
    login: str
    password: str
    
@app.post('/admin')
def admin(item: Admin):
    if item.login == 'admin' and item.password == 'admin':
        return {'status': 'success'}
    else:
        return {'status': 'false'}
    
@app.get('/get_products')
def get_products():
    df = pd.read_csv('frontend/products.csv')
    print(df.values)
    return df.to_dict(orient='records')


import os
import shutil
from fastapi import UploadFile, File, Form # Добавили Form

@app.post("/upload_photo")
async def upload_photo(
    name: str = Form(...),    # Используем Form для текстовых полей
    desc: str = Form(...), 
    price: str = Form(...),
    file: UploadFile = File(...) # Файл идет отдельно
):
    UPLOAD_DIR = "frontend/src/assets" # Путь для статики
    os.makedirs(UPLOAD_DIR, exist_ok=True)
    
    file_path = os.path.join(UPLOAD_DIR, file.filename)
    
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    # Сразу записываем в CSV
    df = pd.read_csv('frontend/products.csv')
    # Добавляем новую строку: фото, имя, описание, цена                                     # 
    new_row = {'id': get_next_id(), "name": name, "desc": desc, "price": price, "photo": f"/home/superrp/projects/BicerOK/BicerOKProjecttypoy/frontend/src/assets/{file.filename}"}
    df = pd.concat([df, pd.DataFrame([new_row])])
    df.to_csv('frontend/products.csv', index=False)
        
    return {"status": "success", "photo_url": f"/home/superrp/projects/BicerOK/BicerOKProjecttypoy/frontend/src/assets/{file.filename}"}