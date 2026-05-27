from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, 
                             QSpinBox, QDoubleSpinBox, QComboBox, QPushButton, 
                             QMessageBox, QTableWidget, QTableWidgetItem)
from PyQt6.QtCore import Qt

class AgregarProductoDialog(QDialog):
    def __init__(self, db_manager, parent=None):
        super().__init__(parent)
        self.db_manager = db_manager
        self.producto_agregado = False
        self.init_ui()
    
    def init_ui(self):
        self.setWindowTitle("Agregar Nuevo Producto")
        self.setGeometry(100, 100, 500, 400)
        
        layout = QVBoxLayout()
        
        # Nombre
        layout.addWidget(QLabel("Nombre del Producto:"))
        self.nombre_input = QLineEdit()
        layout.addWidget(self.nombre_input)
        
        # Categoría
        layout.addWidget(QLabel("Categoría:"))
        self.categoria_combo = QComboBox()
        self.cargar_categorias()
        layout.addWidget(self.categoria_combo)
        
        # Código
        layout.addWidget(QLabel("Código:"))
        self.codigo_input = QLineEdit()
        layout.addWidget(self.codigo_input)
        
        # Descripción
        layout.addWidget(QLabel("Descripción:"))
        self.descripcion_input = QLineEdit()
        layout.addWidget(self.descripcion_input)
        
        # Precio de Compra
        layout.addWidget(QLabel("Precio de Compra ($):"))
        self.precio_compra_spin = QDoubleSpinBox()
        self.precio_compra_spin.setMaximum(999999)
        layout.addWidget(self.precio_compra_spin)
        
        # Precio de Venta
        layout.addWidget(QLabel("Precio de Venta ($):"))
        self.precio_venta_spin = QDoubleSpinBox()
        self.precio_venta_spin.setMaximum(999999)
        layout.addWidget(self.precio_venta_spin)
        
        # Stock Mínimo
        layout.addWidget(QLabel("Stock Mínimo:"))
        self.stock_minimo_spin = QSpinBox()
        self.stock_minimo_spin.setValue(5)
        layout.addWidget(self.stock_minimo_spin)
        
        # Botones
        botones_layout = QHBoxLayout()
        guardar_btn = QPushButton("Guardar Producto")
        guardar_btn.clicked.connect(self.guardar_producto)
        cancelar_btn = QPushButton("Cancelar")
        cancelar_btn.clicked.connect(self.reject)
        botones_layout.addWidget(guardar_btn)
        botones_layout.addWidget(cancelar_btn)
        
        layout.addLayout(botones_layout)
        self.setLayout(layout)
    
    def cargar_categorias(self):
        categorias = self.db_manager.obtener_categorias()
        for cat in categorias:
            self.categoria_combo.addItem(cat['nombre'], cat['id'])
    
    def guardar_producto(self):
        if not self.nombre_input.text():
            QMessageBox.warning(self, "Error", "Ingrese el nombre del producto")
            return
        
        if not self.codigo_input.text():
            QMessageBox.warning(self, "Error", "Ingrese el código del producto")
            return
        
        self.db_manager.agregar_producto(
            nombre=self.nombre_input.text(),
            categoria_id=self.categoria_combo.currentData(),
            codigo=self.codigo_input.text(),
            descripcion=self.descripcion_input.text(),
            precio_compra=self.precio_compra_spin.value(),
            precio_venta=self.precio_venta_spin.value(),
            stock_minimo=self.stock_minimo_spin.value()
        )
        
        QMessageBox.information(self, "Éxito", "Producto agregado correctamente")
        self.producto_agregado = True
        self.accept()


class ActualizarStockDialog(QDialog):
    def __init__(self, db_manager, producto_id, producto_nombre, parent=None):
        super().__init__(parent)
        self.db_manager = db_manager
        self.producto_id = producto_id
        self.producto_nombre = producto_nombre
        self.init_ui()
    
    def init_ui(self):
        self.setWindowTitle(f"Actualizar Stock - {self.producto_nombre}")
        self.setGeometry(100, 100, 400, 300)
        
        layout = QVBoxLayout()
        
        layout.addWidget(QLabel(f"Producto: {self.producto_nombre}"))
        
        # Tipo de movimiento
        layout.addWidget(QLabel("Tipo de Movimiento:"))
        self.tipo_combo = QComboBox()
        self.tipo_combo.addItem("Entrada", "entrada")
        self.tipo_combo.addItem("Salida", "salida")
        layout.addWidget(self.tipo_combo)
        
        # Cantidad
        layout.addWidget(QLabel("Cantidad:"))
        self.cantidad_spin = QSpinBox()
        self.cantidad_spin.setMinimum(1)
        self.cantidad_spin.setMaximum(10000)
        layout.addWidget(self.cantidad_spin)
        
        # Motivo
        layout.addWidget(QLabel("Motivo:"))
        self.motivo_input = QLineEdit()
        layout.addWidget(self.motivo_input)
        
        # Botones
        botones_layout = QHBoxLayout()
        actualizar_btn = QPushButton("Actualizar Stock")
        actualizar_btn.clicked.connect(self.actualizar)
        cancelar_btn = QPushButton("Cancelar")
        cancelar_btn.clicked.connect(self.reject)
        botones_layout.addWidget(actualizar_btn)
        botones_layout.addWidget(cancelar_btn)
        
        layout.addLayout(botones_layout)
        self.setLayout(layout)
    
    def actualizar(self):
        cantidad = self.cantidad_spin.value()
        tipo = self.tipo_combo.currentData()
        motivo = self.motivo_input.text()
        
        if self.db_manager.actualizar_stock(self.producto_id, cantidad, tipo, motivo):
            QMessageBox.information(self, "Éxito", "Stock actualizado correctamente")
            self.accept()
        else:
            QMessageBox.critical(self, "Error", "No se pudo actualizar el stock")
