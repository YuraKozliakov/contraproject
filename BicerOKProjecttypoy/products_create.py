import pandas as pd
import os

file_path = 'products.csv'

# 1. Читаем или создаем каркас
if os.path.exists(file_path) and os.path.getsize(file_path) > 0:
    df = pd.read_csv(file_path)
    # Если столбец 'name' затесался в существующем файле — удаляем его
    if 'name' in df.columns:
        df = df.drop(columns=['name'])
else:
    # Создаем с нуля только то, что нужно
    df = pd.DataFrame(columns=['id']) 

# 2. Добавляем логин и пароль, если их нет
for col in ['name', 'desc', 'price', 'photo']:
    if col not in df.columns:
        df[col] = ""

# 3. Сохраняем чистый результат
df.to_csv(file_path, index=False)

print("Готово! Теперь в файле только id, login и password.")
print("Текущие колонки:", df.columns.tolist())