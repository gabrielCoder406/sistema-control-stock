import sys
from PyQt6.QtWidgets import QApplication, QMessageBox
from ui_main import MainWindow
from database import DatabaseManager
from config import Config

def main():
    app = QApplication(sys.argv)
    
    # Verificar conexión a BD
    try:
        db = DatabaseManager()
        db.close()
    except Exception as e:
        print(f"Error: No se puede conectar a la base de datos")
        print(f"Asegúrate de haber configurado correctamente el archivo .env")
        print(f"Error: {e}")
        sys.exit(1)
    
    ventana = MainWindow()
    ventana.show()
    sys.exit(app.exec())

if __name__ == '__main__':
    main()
