# A.F.A.S.P.
## Sistema ERP / DSS para Floricultura 🌸


**A.F.A.S.P.** es un sistema integral de gestión agrícola y empresarial diseñado para optimizar los procesos operativos, predictivos y administrativos de la florícola **P.S.T.** 

 <img width="1024" height="572" alt="6a0d69d1-74c8-4f78-b06b-23a03b5d1262 (1)" src="https://github.com/user-attachments/assets/e5375f9f-29dc-49e2-b2a1-f33caff49428" />
Imagen Prototipo


## 🎯 Problemática y Enfoque

En el sector florícola, el éxito de los cultivos depende directamente del aprovechamiento de las mejores temporadas de siembra, un control preciso de la humedad de las parcelas y una gestión rigurosa de los tiempos de riego.

**A.F.A.S.P.** aborda esta necesidad mediante un **análisis predictivo** de tiempos de siembra, desarrollo y cosecha, integrando datos históricos con parámetros en tiempo real para maximizar la productividad y minimizar pérdidas.

---

## 🏛️ Clasificación del Sistema

El sistema **A.F.A.S.P.** integra múltiples niveles dentro de la arquitectura de información empresarial:

* **ERP (Enterprise Resource Planning):** Unifica en una sola base de datos centralizada la información de producción agrícola, gestión de personal y administración de inventarios e insumos.
* **TPS (Transaction Processing System):** Captura, procesa y registra en tiempo real las operaciones diarias y rutinas operativas del personal de campo.
* **MIS (Management Information System):** Convierte los datos transaccionales en reportes periódicos, bitácoras e historiales orientados a la supervisión diaria y la auditoría.
* **DSS (Decision Support System):** Utiliza tendencias históricas, estacionalidad y preferencias del mercado para fundamentar las decisiones estratégicas de la alta gerencia.

---

## 🏢 Áreas de Negocio Atendidas

### 🌾 1. Producción y Trazabilidad
* Seguimiento integral del ciclo de cultivo (desde la siembra hasta el corte y empaque).
* Control de humedad, tiempos de riego y factores ambientales por etapa de crecimiento.
* Clasificación y validación de estándares de calidad (longitud del tallo, color, forma).

### 📦 2. Control de Inventarios
* Gestión de insumos agrícolas (semillas, fertilizantes, herramientas).
* Control de existencias de producto terminado listo para comercialización.
* Prevención de desabastecimiento y control de mermas.

### 👥 3. Recursos Humanos
* Asignación de responsabilidades por lote, parcela o invernadero (riego, siembra, supervisión).
* Registro de bitácoras de actividades operativas.
* Optimización y distribución del personal según picos de demanda estacional.

---

## ⚙️ Funcionalidades Principales

- **Gestión de Lotes y Variedades:** Seguimiento detallado por tipo de flor y parcela.
- **Monitoreo y Riego Inteligente:** Ajuste de parámetros de humedad según la etapa fenológica.
- **Control de Calidad:** Registro de fechas de cosecha y métricas físicas de exportación.
- **Inteligencia de Negocio (BI):** Análisis de demanda y tendencias del mercado por temporada.
- **Bitácoras e Históricos:** Reportes completos de ciclo productivo para control interno y auditorías.

---

## 🛠️ Estructura del Proyecto

```plaintext
.
├── docs/                 # Documentación técnica y académica
├── src/                  # Código fuente del sistema
│   ├── modules/          # Producción, Inventario, RRHH
│   └── analytics/        # Módulo de predicción y DSS
├── README.md             # Información principal del repositorio
└── LICENSE               # Licencia del proyecto
```

---

## 📄 Licencia

Este proyecto fue desarrollado con fines académicos para la **Pontificia Universidad Católica del Ecuador**.


### Módulo de Producción
- *En este módulo se crearon modelos para gestionar de forma integral el ciclo agrícola de la florícola (`Parcela`, `VariedadFlor`, `CicloCultivo` y `ControlCalidad`), permitiendo dar trazabilidad desde la siembra hasta la inspección previa a la exportación.

**Problemática que resuelve:**
La falta de un registro centralizado sobre las condiciones ambientales (como el porcentaje de humedad promedio) y los tiempos estimados de cosecha por variedad de flor genera pérdidas por riego inadecuado, retrasos en la planificación de cortes y mermas en la calidad de exportación.

**Reglas de negocio principales:**
1. **Asignación de cultivo:** Todo `CicloCultivo` debe estar vinculado obligatoriamente a una `Parcela` y a una `VariedadFlor` específica.
2. **Monitoreo ambiental:** Cada ciclo registra la fecha de siembra, el porcentaje de humedad promedio y su estado actual (`En crecimiento`, `Cosechado`, etc.).
3. **Estándar de exportación:** Para que un lote pase el `ControlCalidad` y sea marcado como aprobado para exportación (`aprobado_exportacion`), se evalúa la longitud del tallo en centímetros y el color según los estándares de la variedad.