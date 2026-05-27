import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from config import Config
from datetime import datetime

class AlertService:
    @staticmethod
    def send_email_alert(producto_nombre, stock_actual):
        """Enviar alerta por email"""
        try:
            # Configurar servidor SMTP de Gmail
            server = smtplib.SMTP('smtp.gmail.com', 587)
            server.starttls()
            server.login(Config.EMAIL_FROM, Config.EMAIL_PASSWORD)
            
            # Crear mensaje
            mensaje = MIMEMultipart('alternative')
            mensaje['Subject'] = f"⚠️ ALERTA: Stock bajo - {producto_nombre}"
            mensaje['From'] = Config.EMAIL_FROM
            mensaje['To'] = Config.EMAIL_TO
            
            # Cuerpo del email
            cuerpo_html = f"""
            <html>
                <body style="font-family: Arial, sans-serif;">
                    <div style="background-color: #f44336; color: white; padding: 20px; border-radius: 5px;">
                        <h2>⚠️ ALERTA DE STOCK BAJO</h2>
                        <p><strong>Producto:</strong> {producto_nombre}</p>
                        <p><strong>Stock Actual:</strong> {stock_actual} unidades</p>
                        <p><strong>Stock Mínimo:</strong> {Config.ALERT_THRESHOLD} unidades</p>
                        <p><strong>Fecha/Hora:</strong> {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}</p>
                        <p style="color: yellow;">⚠️ Se requiere reposición inmediata</p>
                    </div>
                </body>
            </html>
            """
            
            parte_html = MIMEText(cuerpo_html, 'html')
            mensaje.attach(parte_html)
            
            # Enviar
            server.sendmail(Config.EMAIL_FROM, Config.EMAIL_TO, mensaje.as_string())
            server.quit()
            print(f"✓ Alerta enviada por email: {producto_nombre}")
            return True
        except Exception as e:
            print(f"✗ Error al enviar email: {e}")
            return False
    
    @staticmethod
    def show_desktop_alert(titulo, mensaje):
        """Mostrar alerta en escritorio (mediante mensaje emergente)"""
        try:
            print(f"✓ Alerta en pantalla: {titulo} - {mensaje}")
            return True
        except Exception as e:
            print(f"Error: {e}")
            return False
