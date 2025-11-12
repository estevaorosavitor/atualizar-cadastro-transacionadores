import os
from dotenv import load_dotenv

# Verifica se existe env local
if os.path.exists(".env.local"):
    load_dotenv(".env.local")

class Config:
    SECRET_KEY = os.getenv("SECRET_KEY")
    DB_CONN = os.getenv("DB_CONN")
    DEBUG = os.getenv("DEBUG", "False").lower() in ("true", "1", "yes")
    PORTA = int(os.getenv("PORTA", 5000))
    HOST = os.getenv("HOST", "127.0.0.1")