import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # Base de datos
    DB_HOST = os.getenv('DB_HOST', 'localhost')
    DB_USER = os.getenv('DB_USER', 'root')
    DB_PASSWORD = os.getenv('DB_PASSWORD', '')
    DB_NAME = os.getenv('DB_NAME', 'sistema_stock')
    
    # Email
    EMAIL_FROM = os.getenv('EMAIL_FROM', '')
    EMAIL_PASSWORD = os.getenv('EMAIL_PASSWORD', '')
    EMAIL_TO = os.getenv('EMAIL_TO', '')
    
    # Alertas
    ALERT_THRESHOLD = int(os.getenv('ALERT_THRESHOLD', 5))
    
    # Interfaz
    WINDOW_WIDTH = 1200
    WINDOW_HEIGHT = 700
    WINDOW_TITLE = "Sistema de Control de Stock"
