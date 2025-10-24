import os
from dotenv import load_dotenv

# Carrega as variáveis de ambiente do .env
load_dotenv()

class Config:
    SECRET_KEY = os.getenv("SECRET_KEY")
    DB_CONN = os.getenv("DB_CONN")
    DEBUG = os.getenv("DEBUG", "False").lower() in ("true", "1", "yes")
    PORTA = int(os.getenv("PORTA", 5000))
    HOST = os.getenv("HOST", "127.0.0.1")