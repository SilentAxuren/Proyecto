from mongoengine import Document, StringField, FloatField, IntField, DateTimeField, ReferenceField
from datetime import datetime

class CategoriaInsumo(Document):
    nombre = StringField(required=True, unique=True, max_length=100)
    descripcion = StringField(max_length=250)

    def __str__(self):
        return self.nombre

class Insumo(Document):
    codigo = StringField(required=True, unique=True, max_length=50)
    nombre = StringField(required=True, max_length=150)
    categoria = ReferenceField(CategoriaInsumo, required=True)
    stock_actual = FloatField(required=True, default=0.0)
    stock_minimo = FloatField(required=True, default=10.0)
    unidad_medida = StringField(required=True, max_length=30)
    costo_unitario = FloatField(required=True, default=0.0)

    def __str__(self):
        return f"{self.codigo} - {self.nombre}"

class LoteProductoTerminado(Document):
    codigo_lote = StringField(required=True, unique=True, max_length=50)
    variedad_flor = StringField(required=True, max_length=100)
    cantidad_tallos = IntField(required=True, default=0)
    calidad = StringField(default="Exportación", max_length=50)
    parcela_origen_id = StringField(required=True, max_length=50)
    fecha_ingreso = DateTimeField(default=datetime.now)

class MovimientoInventario(Document):
    tipo_movimiento = StringField(required=True, choices=["ENTRADA", "SALIDA_PRODUCCION", "ASIGNACION_RRHH", "MERMA"])
    insumo = ReferenceField(Insumo, required=True)
    cantidad = FloatField(required=True)
    id_transaccion_origen = StringField(required=True, max_length=100)
    observacion = StringField(max_length=250)
    fecha = DateTimeField(default=datetime.now)