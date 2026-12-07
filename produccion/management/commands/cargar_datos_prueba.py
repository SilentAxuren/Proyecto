"""Carga datos de prueba de Producción (e insumos de Inventarios) en MongoDB.

Uso:  python manage.py cargar_datos_prueba
Es idempotente: se puede ejecutar varias veces sin duplicar registros.
"""
from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from inventarios.models import CategoriaInsumo, Insumo, LoteProductoTerminado
from inventarios.services import recibir_cosecha_produccion
from produccion.models import (CicloCultivo, ControlCalidad, Parcela,
                               RegistroRiego, VariedadFlor)


class Command(BaseCommand):
    help = "Crea parcelas, variedades, ciclos históricos e insumos de prueba."

    def handle(self, *args, **options):
        hoy = timezone.localdate()

        # ---- Inventarios: insumos para la siembra (caso válido y excepción)
        categoria = CategoriaInsumo.objects(nombre="Semillas").first() or \
            CategoriaInsumo(nombre="Semillas", descripcion="Semillas y esquejes").save()
        for codigo, nombre, stock in [("SEM-ROSA", "Esquejes de rosa", 500.0),
                                      ("SEM-POCO", "Esquejes de clavel (stock bajo)", 5.0)]:
            if not Insumo.objects(codigo=codigo).first():
                Insumo(codigo=codigo, nombre=nombre, categoria=categoria, stock_actual=stock,
                       stock_minimo=10.0, unidad_medida="unidades", costo_unitario=0.25).save()

        # ---- Producción: catálogos
        p1, _ = Parcela.objects.get_or_create(nombre="Invernadero Norte", defaults={
            "ubicacion": "Cayambe - Bloque A", "tamano_m2": 500})
        p2, _ = Parcela.objects.get_or_create(nombre="Invernadero Sur", defaults={
            "ubicacion": "Cayambe - Bloque B", "tamano_m2": 800})
        rosa, _ = VariedadFlor.objects.get_or_create(nombre_flor="Rosa Freedom", defaults={
            "tiempo_estimado_cosecha_dias": 90, "humedad_optima": 75})
        clavel, _ = VariedadFlor.objects.get_or_create(nombre_flor="Clavel Estándar", defaults={
            "tiempo_estimado_cosecha_dias": 70, "humedad_optima": 55})

        # ---- Producción: historial para MIS/DSS (solo si no existe)
        if not CicloCultivo.objects.exists():
            historial = [
                (p1, rosa, 22000, True), (p2, rosa, 31000, True), (p1, clavel, 16000, True),
                (p2, clavel, 20000, True), (p1, rosa, 9000, False),
            ]
            for i, (parcela, variedad, tallos, aprobado) in enumerate(historial, start=1):
                siembra = hoy - timedelta(days=130 + i)
                ciclo = CicloCultivo.objects.create(
                    parcela=parcela, variedad=variedad, fecha_siembra=siembra,
                    humedad_promedio=68, id_transaccion_siembra=f"PROD-SIEMBRA-HIST{i:02d}",
                    fecha_cosecha=hoy - timedelta(days=10 + i), cantidad_tallos_cosechados=tallos,
                    id_transaccion_cosecha=f"PROD-COS-HIST{i:02d}",
                    estado=CicloCultivo.ESTADO_EN_INVENTARIO if aprobado else CicloCultivo.ESTADO_DESCARTADO,
                )
                RegistroRiego.objects.create(ciclo=ciclo, fecha=siembra + timedelta(days=7),
                                             litros=1200, humedad_medida=68)
                ControlCalidad.objects.create(
                    ciclo=ciclo, longitud_cm=68 if aprobado else 48, color="Rojo",
                    forma="Recta" if aprobado else "Deforme", aprobado_exportacion=aprobado,
                    motivo_rechazo="" if aprobado else "Longitud 48.0 cm menor al mínimo de 60 cm; Tallo deforme",
                )
                if aprobado and not LoteProductoTerminado.objects(codigo_lote=ciclo.id_transaccion_cosecha).first():
                    recibir_cosecha_produccion(ciclo.id_transaccion_cosecha, variedad.nombre_flor,
                                               tallos, "Exportación", str(parcela.pk))

        # ---- Ciclo vivo para la demostración (listo para cosechar)
        if not CicloCultivo.objects.filter(id_transaccion_siembra="PROD-SIEMBRA-DEMO01").exists():
            CicloCultivo.objects.create(
                parcela=p1, variedad=rosa, fecha_siembra=hoy - timedelta(days=90),
                humedad_promedio=70, id_transaccion_siembra="PROD-SIEMBRA-DEMO01")

        self.stdout.write(self.style.SUCCESS("Datos de prueba de Producción cargados en MongoDB."))
