# Run once: python init_db.py
import mysql.connector
from werkzeug.security import generate_password_hash
import config

conn = mysql.connector.connect(host=config.DB_HOST, user=config.DB_USER,
                               password=config.DB_PASSWORD)
cur = conn.cursor()
with open("schema.sql") as f:
    for stmt in f.read().split(";"):
        if stmt.strip():
            cur.execute(stmt)
cur.execute("USE " + config.DB_NAME)
cur.execute("SELECT id FROM users WHERE email=%s", ("admin@campus.com",))
if not cur.fetchone():
    cur.execute("INSERT INTO users(name,email,password,role) VALUES(%s,%s,%s,'admin')",
                ("Admin", "admin@campus.com", generate_password_hash("admin123")))
for lab, cap in [("Computer Lab 1", 40), ("Computer Lab 2", 40), ("AI Lab", 30), ("Physics Lab", 25)]:
    cur.execute("INSERT IGNORE INTO labs(name,capacity) VALUES(%s,%s)", (lab, cap))
conn.commit()
conn.close()
print("Done. Admin login -> admin@campus.com / admin123")
