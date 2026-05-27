import mysql.connector
from mysql.connector import Error
from config import Config
from datetime import datetime

class DatabaseManager:
    def __init__(self):
        self.connection = None
        self.cursor = None
        self.connect()
    
    def connect(self):
        """Conectar a la base de datos MySQL"""
        try:
            self.connection = mysql.connector.connect(
                host=Config.DB_HOST,
                user=Config.DB_USER,
                password=Config.DB_PASSWORD,
                database=Config.DB_NAME
            )
            self.cursor = self.connection.cursor(dictionary=True)
            print("✓ Conectado a MySQL")
            self.create_tables()
        except Error as e:
            print(f"✗ Error de conexión: {e}")
            raise
    
    def create_tables(self):
        """Crear tablas si no existen"""
        queries = [
            """CREATE TABLE IF NOT EXISTS categorias (
                id INT PRIMARY KEY AUTO_INCREMENT,
                nombre VARCHAR(100) NOT NULL UNIQUE,
                descripcion TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )""",
            
            """CREATE TABLE IF NOT EXISTS productos (
                id INT PRIMARY KEY AUTO_INCREMENT,
                nombre VARCHAR(150) NOT NULL,
                categoria_id INT NOT NULL,
                codigo VARCHAR(50) UNIQUE,
                descripcion TEXT,
                precio_compra DECIMAL(10,2),
                precio_venta DECIMAL(10,2),
                stock_actual INT DEFAULT 0,
                stock_minimo INT DEFAULT 5,
                estado ENUM('activo', 'inactivo') DEFAULT 'activo',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                FOREIGN KEY (categoria_id) REFERENCES categorias(id),
                INDEX idx_categoria (categoria_id),
                INDEX idx_codigo (codigo)
            )""",
            
            """CREATE TABLE IF NOT EXISTS movimientos (
                id INT PRIMARY KEY AUTO_INCREMENT,
                producto_id INT NOT NULL,
                tipo ENUM('entrada', 'salida') NOT NULL,
                cantidad INT NOT NULL,
                stock_anterior INT,
                stock_nuevo INT,
                motivo VARCHAR(200),
                usuario VARCHAR(100),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (producto_id) REFERENCES productos(id),
                INDEX idx_producto (producto_id),
                INDEX idx_fecha (created_at)
            )""",
            
            """CREATE TABLE IF NOT EXISTS alertas (
                id INT PRIMARY KEY AUTO_INCREMENT,
                producto_id INT NOT NULL,
                tipo ENUM('bajo_stock', 'falta_producto') NOT NULL,
                mensaje TEXT,
                leida BOOLEAN DEFAULT FALSE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (producto_id) REFERENCES productos(id),
                INDEX idx_producto (producto_id)
            )"""
        ]
        
        for query in queries:
            try:
                self.cursor.execute(query)
                self.connection.commit()
            except Error as e:
                if "already exists" not in str(e):
                    print(f"Error creating table: {e}")
    
    def execute_query(self, query, params=None):
        """Ejecutar una consulta"""
        try:
            if params:
                self.cursor.execute(query, params)
            else:
                self.cursor.execute(query)
            self.connection.commit()
            return True
        except Error as e:
            print(f"Error: {e}")
            return False
    
    def fetch_all(self, query, params=None):
        """Obtener todos los registros"""
        try:
            if params:
                self.cursor.execute(query, params)
            else:
                self.cursor.execute(query)
            return self.cursor.fetchall()
        except Error as e:
            print(f"Error: {e}")
            return []
    
    def fetch_one(self, query, params=None):
        """Obtener un registro"""
        try:
            if params:
                self.cursor.execute(query, params)
            else:
                self.cursor.execute(query)
            return self.cursor.fetchone()
        except Error as e:
            print(f"Error: {e}")
            return None
    
    # OPERACIONES DE CATEGORÍAS
    def agregar_categoria(self, nombre, descripcion=""):
        query = "INSERT INTO categorias (nombre, descripcion) VALUES (%s, %s)"
        return self.execute_query(query, (nombre, descripcion))
    
    def obtener_categorias(self):
        query = "SELECT * FROM categorias ORDER BY nombre"
        return self.fetch_all(query)
    
    # OPERACIONES DE PRODUCTOS
    def agregar_producto(self, nombre, categoria_id, codigo, descripcion, 
                        precio_compra, precio_venta, stock_minimo):
        query = """INSERT INTO productos 
                  (nombre, categoria_id, codigo, descripcion, precio_compra, 
                   precio_venta, stock_minimo) 
                  VALUES (%s, %s, %s, %s, %s, %s, %s)"""
        return self.execute_query(query, (nombre, categoria_id, codigo, descripcion, 
                                         precio_compra, precio_venta, stock_minimo))
    
    def obtener_productos(self, categoria_id=None):
        if categoria_id:
            query = """SELECT p.*, c.nombre as categoria 
                      FROM productos p 
                      JOIN categorias c ON p.categoria_id = c.id 
                      WHERE p.categoria_id = %s AND p.estado = 'activo'
                      ORDER BY p.nombre"""
            return self.fetch_all(query, (categoria_id,))
        else:
            query = """SELECT p.*, c.nombre as categoria 
                      FROM productos p 
                      JOIN categorias c ON p.categoria_id = c.id 
                      WHERE p.estado = 'activo'
                      ORDER BY p.nombre"""
            return self.fetch_all(query)
    
    def obtener_producto_por_id(self, producto_id):
        query = """SELECT p.*, c.nombre as categoria 
                  FROM productos p 
                  JOIN categorias c ON p.categoria_id = c.id 
                  WHERE p.id = %s"""
        return self.fetch_one(query, (producto_id,))
    
    def actualizar_stock(self, producto_id, cantidad, tipo, motivo="", usuario="Sistema"):
        """Actualizar stock y registrar movimiento"""
        try:
            # Obtener producto actual
            producto = self.obtener_producto_por_id(producto_id)
            if not producto:
                return False
            
            stock_anterior = producto['stock_actual']
            stock_nuevo = stock_anterior + cantidad if tipo == 'entrada' else stock_anterior - cantidad
            
            if stock_nuevo < 0:
                print("Stock no puede ser negativo")
                return False
            
            # Actualizar producto
            query_update = "UPDATE productos SET stock_actual = %s WHERE id = %s"
            self.execute_query(query_update, (stock_nuevo, producto_id))
            
            # Registrar movimiento
            query_mov = """INSERT INTO movimientos 
                          (producto_id, tipo, cantidad, stock_anterior, stock_nuevo, motivo, usuario) 
                          VALUES (%s, %s, %s, %s, %s, %s, %s)"""
            self.execute_query(query_mov, (producto_id, tipo, cantidad, stock_anterior, 
                                          stock_nuevo, motivo, usuario))
            
            # Verificar si debe generar alerta
            if stock_nuevo <= Config.ALERT_THRESHOLD:
                self.crear_alerta(producto_id, 'bajo_stock', 
                                f"Stock bajo: {stock_nuevo} unidades")
            
            return True
        except Exception as e:
            print(f"Error: {e}")
            return False
    
    # OPERACIONES DE MOVIMIENTOS
    def obtener_movimientos(self, producto_id=None, limite=100):
        if producto_id:
            query = """SELECT m.*, p.nombre as producto 
                      FROM movimientos m 
                      JOIN productos p ON m.producto_id = p.id 
                      WHERE m.producto_id = %s 
                      ORDER BY m.created_at DESC 
                      LIMIT %s"""
            return self.fetch_all(query, (producto_id, limite))
        else:
            query = """SELECT m.*, p.nombre as producto 
                      FROM movimientos m 
                      JOIN productos p ON m.producto_id = p.id 
                      ORDER BY m.created_at DESC 
                      LIMIT %s"""
            return self.fetch_all(query, (limite,))
    
    # OPERACIONES DE ALERTAS
    def crear_alerta(self, producto_id, tipo, mensaje):
        query = """INSERT INTO alertas (producto_id, tipo, mensaje) 
                  VALUES (%s, %s, %s)"""
        return self.execute_query(query, (producto_id, tipo, mensaje))
    
    def obtener_alertas(self, no_leidas=True):
        if no_leidas:
            query = """SELECT a.*, p.nombre as producto 
                      FROM alertas a 
                      JOIN productos p ON a.producto_id = p.id 
                      WHERE a.leida = FALSE 
                      ORDER BY a.created_at DESC"""
        else:
            query = """SELECT a.*, p.nombre as producto 
                      FROM alertas a 
                      JOIN productos p ON a.producto_id = p.id 
                      ORDER BY a.created_at DESC"""
        return self.fetch_all(query)
    
    def marcar_alerta_leida(self, alerta_id):
        query = "UPDATE alertas SET leida = TRUE WHERE id = %s"
        return self.execute_query(query, (alerta_id,))
    
    def obtener_productos_bajo_stock(self):
        query = """SELECT p.*, c.nombre as categoria 
                  FROM productos p 
                  JOIN categorias c ON p.categoria_id = c.id 
                  WHERE p.stock_actual <= %s AND p.estado = 'activo'
                  ORDER BY p.stock_actual ASC"""
        return self.fetch_all(query, (Config.ALERT_THRESHOLD,))
    
    def close(self):
        """Cerrar conexión"""
        if self.connection:
            self.cursor.close()
            self.connection.close()
            print("Conexión cerrada")
