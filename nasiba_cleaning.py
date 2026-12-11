import pandas as pd
from sqlalchemy import create_engine

# 1. SQL Server bazasiga ulanish (O'z server va baza nomlaringizni yozing)
# Masalan, chap panelda ko'ringan "ravshan (SQL Server)" va bazalardan biri:
server = 'localhost'       # yoki server nomi (masalan: 'RAVSHAN\SQLEXPRESS')
database = 'Nasiba_Distribution' # Chap tomonda ko'rinib turgan bazalardan biri

# Ulanish satrini yaratish (Windows Authentication uchun)
engine = create_engine(f"mssql+pyodbc://@{server}/{database}?driver=ODBC+Driver+17+for+SQL+Server&trusted_connection=yes")

# 2. 'visits' jadvalidagi barcha ma'lumotlarni DataFrame'ga o'qib olish
query = "SELECT * FROM visits"
df = pd.read_sql(query, engine)

# 3. Ma'lumotlar yuklanganini tekshirish uchun bosh qismini chiqaramiz
print(df.head())

# 4. Endi rasmda yozgan SQL so'rovlaringizni Pandas yordamida ham bajarishingiz mumkin:
# Masalan, SQL'dagi: SELECT COUNT(*) FROM visits WHERE quantity > 18000
filtered_df = df[df['amount'] > 18000] # yoki quantity ustuni bo'yicha
print(f"Shartga mos qatorlar soni: {len(filtered_df)}")

# 5. Agar xohlasangiz, buni qulaylik uchun CSV faylga saqlab qo'yishingiz mumkin:
df.to_csv("visits_export.csv", index=False, encoding='utf-8-sig')
print("Ma'lumotlar muvaffaqiyatli CSV ga saqlandi!")