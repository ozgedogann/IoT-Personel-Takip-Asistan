import sqlite3

# Veritabanı dosyasını oluştur
conn = sqlite3.connect("shipyard.db")
cursor = conn.cursor()

# Tabloları oluştur
cursor.execute("""
CREATE TABLE IF NOT EXISTS Personnel (
    PersonnelId INTEGER PRIMARY KEY,
    FullName TEXT,
    DepartmentId INTEGER
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS Department (
    DepartmentId INTEGER PRIMARY KEY,
    DepartmentName TEXT
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS Location (
    LocationId INTEGER PRIMARY KEY,
    LocationName TEXT
)
""")

# Örnek test verilerini ekle
cursor.executemany("INSERT OR REPLACE INTO Personnel VALUES (?, ?, ?)", [
    (1, "Ahmet Yılmaz", 10),
    (2, "Ayşe Kaya", 20),
    (3, "Mehmet Demir", 10)
])

cursor.executemany("INSERT OR REPLACE INTO Department VALUES (?, ?)", [
    (10, "Yazılım / İSG"),
    (20, "Saha Operasyon")
])

cursor.executemany("INSERT OR REPLACE INTO Location VALUES (?, ?)", [
    (101, "A Blok / Giriş"),
    (102, "B Blok / Depo"),
    (103, "Ana İskele")
])

conn.commit()
conn.close()

print("Veritabanı başarıyla oluşturuldu!")