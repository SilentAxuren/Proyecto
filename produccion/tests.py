"""Pruebas de las reglas de negocio de Producción (no requieren base de datos).

Ejecutar:  python manage.py test produccion
"""
from django.test import SimpleTestCase

from . import logic


class CalidadTests(SimpleTestCase):
    def test_lote_valido_se_aprueba(self):
        self.assertEqual(logic.evaluar_calidad(70, "Rojo", "Recta"), (True, ""))

    def test_tallo_corto_se_rechaza(self):
        aprobado, motivo = logic.evaluar_calidad(45, "Rojo", "Recta")
        self.assertFalse(aprobado)
        self.assertIn("Longitud", motivo)

    def test_color_y_forma_acumulan_motivos(self):
        aprobado, motivo = logic.evaluar_calidad(70, "Manchado", "Deforme")
        self.assertFalse(aprobado)
        self.assertIn("Color", motivo)
        self.assertIn("deforme", motivo)


class MisTests(SimpleTestCase):
    def test_porcentaje_exportacion(self):
        self.assertEqual(logic.porcentaje_exportacion(4, 5), 80.0)
        self.assertEqual(logic.porcentaje_exportacion(0, 0), 0.0)

    def test_rendimiento_por_m2(self):
        self.assertEqual(logic.rendimiento_por_m2(22000, 500), 44.0)
        self.assertEqual(logic.rendimiento_por_m2(100, 0), 0.0)


class DssTests(SimpleTestCase):
    VARIEDADES = [
        {"nombre": "Rosa", "dias_cosecha": 90, "rendimiento_m2": 50.0,
         "tasa_exportacion": 0.8, "humedad_optima": 75},
        {"nombre": "Clavel", "dias_cosecha": 70, "rendimiento_m2": 35.0,
         "tasa_exportacion": 0.9, "humedad_optima": 55},
    ]

    def test_recomienda_la_de_mayor_ingreso(self):
        _, rec = logic.evaluar_alternativas(self.VARIEDADES, 500, 75, 0.35, 100)
        self.assertEqual(rec["nombre"], "Rosa")

    def test_cambiar_humedad_cambia_la_recomendacion(self):
        _, rec = logic.evaluar_alternativas(self.VARIEDADES, 500, 40, 0.35, 100)
        self.assertEqual(rec["nombre"], "Clavel")

    def test_restriccion_de_dias_descarta_alternativa(self):
        _, rec = logic.evaluar_alternativas(self.VARIEDADES, 500, 75, 0.35, 80)
        self.assertEqual(rec["nombre"], "Clavel")

    def test_ninguna_opcion_viable(self):
        _, rec = logic.evaluar_alternativas(self.VARIEDADES, 500, 75, 0.35, 30)
        self.assertIsNone(rec)

    def test_sensibilidad_devuelve_una_fila_por_humedad(self):
        filas = logic.tabla_sensibilidad(self.VARIEDADES, 500, 0.35, 100)
        self.assertEqual(len(filas), 6)
        self.assertEqual({f["recomendada"] for f in filas}, {"Rosa", "Clavel"})
