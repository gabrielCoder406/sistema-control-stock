from PyQt6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                             QPushButton, QLabel, QTabWidget, QTableWidget, 
                             QTableWidgetItem, QMessageBox, QStatusBar, QHeaderView,
                             QDialog, QSpinBox, QComboBox, QLineEdit)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QIcon, QColor
from database import DatabaseManager
from alerts import AlertService
from ui_dialogs import AgregarProductoDialog, ActualizarStockDialog
from config import Config
from datetime import datetime

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.db_manager = DatabaseManager()
        self.init_ui()
        self.verificar_alertas()
        
        # Timer para verificar alertas cada 5 minutos
        self.timer = QTimer()
        self.timer.timeout.connect(self.verificar_alertas)
        self.timer.start(300000)  # 5 minutos
    
    def init_ui(self):
        self.setWindowTitle(Config.WINDOW_TITLE)
        self.setGeometry(100, 100, Config.WINDOW_WIDTH, Config.WINDOW_HEIGHT)
        
        # Widget central
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Layout principal
        main_layout = QVBoxLayout()
        
        # Barra de herramientas
        toolbar_layout = QHBoxLayout()
        
        btn_nuevo_producto = QPushButton("➕ Nuevo Producto")
        btn_nuevo_producto.clicked.connect(self.abrir_dialogo_producto)
        
        btn_actualizar_stock = QPushButton("📦 Actualizar Stock")
        btn_actualizar_stock.clicked.connect(self.abrir_dialogo_actualizar_stock)
        
        btn_reporte = QPushButton("📊 Generar Reporte")
        btn_reporte.clicked.connect(self.generar_reporte)
        
        btn_productos_bajo_stock = QPushButton("⚠️ Bajo Stock")
        btn_productos_bajo_stock.clicked.connect(self.mostrar_bajo_stock)
        
        btn_crear_categoria = QPushButton("📂 Nueva Categoría")
        btn_crear_categoria.clicked.connect(self.crear_categoria)
        
        toolbar_layout.addWidget(btn_nuevo_producto)
        toolbar_layout.addWidget(btn_actualizar_stock)
        toolbar_layout.addWidget(btn_reporte)
        toolbar_layout.addWidget(btn_productos_bajo_stock)
        toolbar_layout.addWidget(btn_crear_categoria)
        toolbar_layout.addStretch()
        
        main_layout.addLayout(toolbar_layout)
        
        # Tabs
        self.tabs = QTabWidget()
        
        # Tab 1: Productos
        self.tabla_productos = QTableWidget()
        self.tabla_productos.setColumnCount(7)
        self.tabla_productos.setHorizontalHeaderLabels([
            "ID", "Producto", "Categoría", "Stock", "Precio Venta", "Última Actualización", "Acciones"
        ])
        self.tabla_productos.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.tabs.addTab(self.tabla_productos, "📦 Inventario")
        self.cargar_productos()
        
        # Tab 2: Movimientos
        self.tabla_movimientos = QTableWidget()
        self.tabla_movimientos.setColumnCount(6)
        self.tabla_movimientos.setHorizontalHeaderLabels([
            "Fecha", "Producto", "Tipo", "Cantidad", "Stock", "Motivo"
        ])
        self.tabla_movimientos.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.tabs.addTab(self.tabla_movimientos, "📊 Movimientos")
        self.cargar_movimientos()
        
        # Tab 3: Alertas
        self.tabla_alertas = QTableWidget()
        self.tabla_alertas.setColumnCount(4)
        self.tabla_alertas.setHorizontalHeaderLabels([
            "Producto", "Tipo", "Mensaje", "Fecha"
        ])
        self.tabla_alertas.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.tabs.addTab(self.tabla_alertas, "🔔 Alertas")
        self.cargar_alertas()
        
        main_layout.addWidget(self.tabs)
        
        central_widget.setLayout(main_layout)
        
        # Barra de estado
        self.statusBar().showMessage("Sistema de Control de Stock - Listo")
    
    def cargar_productos(self):
        """Cargar productos en la tabla"""
        self.tabla_productos.setRowCount(0)
        productos = self.db_manager.obtener_productos()
        
        for row, producto in enumerate(productos):
            self.tabla_productos.insertRow(row)
            
            items = [
                str(producto['id']),
                producto['nombre'],
                producto['categoria'],
                str(producto['stock_actual']),
                f"${producto['precio_venta']:.2f}" if producto['precio_venta'] else "$0.00",
                producto['updated_at'].strftime('%d/%m/%Y %H:%M') if producto['updated_at'] else "N/A"
            ]
            
            for col, item_text in enumerate(items):
                item = QTableWidgetItem(item_text)
                self.tabla_productos.setItem(row, col, item)
                
                # Resaltar bajo stock en rojo
                if col == 3 and int(item_text) <= Config.ALERT_THRESHOLD:
                    item.setBackground(QColor(255, 200, 200))
            
            # Botón de acción
            btn_actualizar = QPushButton("Actualizar")
            btn_actualizar.clicked.connect(lambda checked, p_id=producto['id'], p_name=producto['nombre']: 
                                          self.abrir_dialogo_actualizar_stock(p_id, p_name))
            self.tabla_productos.setCellWidget(row, 6, btn_actualizar)
    
    def cargar_movimientos(self):
        """Cargar movimientos en la tabla"""
        self.tabla_movimientos.setRowCount(0)
        movimientos = self.db_manager.obtener_movimientos()
        
        for row, mov in enumerate(movimientos):
            self.tabla_movimientos.insertRow(row)
            
            items = [
                mov['created_at'].strftime('%d/%m/%Y %H:%M') if mov['created_at'] else "N/A",
                mov['producto'],
                mov['tipo'].upper(),
                str(mov['cantidad']),
                str(mov['stock_nuevo']),
                mov['motivo'] or "N/A"
            ]
            
            for col, item_text in enumerate(items):
                self.tabla_movimientos.setItem(row, col, QTableWidgetItem(item_text))
    
    def cargar_alertas(self):
        """Cargar alertas en la tabla"""
        self.tabla_alertas.setRowCount(0)
        alertas = self.db_manager.obtener_alertas()
        
        for row, alerta in enumerate(alertas):
            self.tabla_alertas.insertRow(row)
            
            items = [
                alerta['producto'],
                alerta['tipo'],
                alerta['mensaje'],
                alerta['created_at'].strftime('%d/%m/%Y %H:%M') if alerta['created_at'] else "N/A"
            ]
            
            for col, item_text in enumerate(items):
                item = QTableWidgetItem(item_text)
                if not alerta['leida']:
                    item.setBackground(QColor(255, 255, 200))
                self.tabla_alertas.setItem(row, col, item)
    
    def abrir_dialogo_producto(self):
        """Abrir diálogo para agregar producto"""
        dialog = AgregarProductoDialog(self.db_manager, self)
        if dialog.exec() == dialog.Accepted:
            self.cargar_productos()
            self.statusBar().showMessage("Producto agregado")
    
    def abrir_dialogo_actualizar_stock(self, producto_id=None, producto_nombre=None):
        """Abrir diálogo para actualizar stock"""
        if not producto_id:
            # Si no se proporciona, usar la fila seleccionada
            row = self.tabla_productos.currentRow()
            if row < 0:
                QMessageBox.warning(self, "Error", "Seleccione un producto")
                return
            producto_id = int(self.tabla_productos.item(row, 0).text())
            producto_nombre = self.tabla_productos.item(row, 1).text()
        
        dialog = ActualizarStockDialog(self.db_manager, producto_id, producto_nombre, self)
        if dialog.exec() == dialog.Accepted:
            self.cargar_productos()
            self.cargar_movimientos()
            self.cargar_alertas()
            self.statusBar().showMessage("Stock actualizado")
    
    def crear_categoria(self):
        """Crear nueva categoría"""
        dialog = QDialog(self)
        dialog.setWindowTitle("Nueva Categoría")
        dialog.setGeometry(100, 100, 300, 150)
        
        layout = QVBoxLayout()
        
        layout.addWidget(QLabel("Nombre de la Categoría:"))
        nombre_input = QLineEdit()
        layout.addWidget(nombre_input)
        
        layout.addWidget(QLabel("Descripción:"))
        descripcion_input = QLineEdit()
        layout.addWidget(descripcion_input)
        
        btn_guardar = QPushButton("Guardar")
        btn_guardar.clicked.connect(lambda: self.guardar_categoria(nombre_input.text(), descripcion_input.text(), dialog))
        layout.addWidget(btn_guardar)
        
        dialog.setLayout(layout)
        dialog.exec()
    
    def guardar_categoria(self, nombre, descripcion, dialog):
        if not nombre:
            QMessageBox.warning(self, "Error", "Ingrese el nombre de la categoría")
            return
        
        if self.db_manager.agregar_categoria(nombre, descripcion):
            QMessageBox.information(self, "Éxito", "Categoría creada correctamente")
            dialog.accept()
        else:
            QMessageBox.critical(self, "Error", "La categoría ya existe")
    
    def mostrar_bajo_stock(self):
        """Mostrar productos con bajo stock"""
        productos = self.db_manager.obtener_productos_bajo_stock()
        
        if not productos:
            QMessageBox.information(self, "Información", "No hay productos con bajo stock")
            return
        
        mensaje = "Productos con Stock Bajo:\n\n"
        for p in productos:
            mensaje += f"• {p['nombre']} ({p['categoria']}): {p['stock_actual']} unidades\n"
        
        QMessageBox.warning(self, "⚠️ Productos con Bajo Stock", mensaje)
    
    def generar_reporte(self):
        """Generar reporte"""
        productos = self.db_manager.obtener_productos()
        
        reporte = "=== REPORTE DE INVENTARIO ===\n"
        reporte += f"Fecha: {datetime.now().strftime('%d/%m/%Y %H:%M')}\n\n"
        
        total_valor = 0
        for p in productos:
            valor = p['stock_actual'] * (p['precio_venta'] if p['precio_venta'] else 0)
            total_valor += valor
            reporte += f"{p['nombre']}: {p['stock_actual']} unidades - ${valor:.2f}\n"
        
        reporte += f"\nValor Total de Inventario: ${total_valor:.2f}"
        
        QMessageBox.information(self, "Reporte de Inventario", reporte)
    
    def verificar_alertas(self):
        """Verificar y enviar alertas"""
        productos_bajo_stock = self.db_manager.obtener_productos_bajo_stock()
        
        for producto in productos_bajo_stock:
            # Enviar alerta por email
            AlertService.send_email_alert(producto['nombre'], producto['stock_actual'])
            
            # Mostrar alerta en pantalla
            AlertService.show_desktop_alert(
                "⚠️ ALERTA DE STOCK BAJO",
                f"Producto: {producto['nombre']}\nStock: {producto['stock_actual']} unidades"
            )
        
        self.cargar_alertas()
    
    def closeEvent(self, event):
        """Al cerrar la aplicación"""
        self.timer.stop()
        self.db_manager.close()
        event.accept()
