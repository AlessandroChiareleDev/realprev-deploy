from passlib.context import CryptContext
import sqlite3

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
new_hash = pwd_context.hash("senha123")

conn = sqlite3.connect("C:/Dev/Projeto/python-backend/s2501.db")
c = conn.cursor()
c.execute("UPDATE users SET hashed_password=? WHERE username=?", (new_hash, "Lobo"))
conn.commit()

verify = pwd_context.verify("senha123", new_hash)
print(f"Updated {c.rowcount} row(s). Verify: {verify}")
conn.close()
