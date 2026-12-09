<p align="center">
  <img src="sources/img/banner_afasp.png" alt="A.F.A.S.P. – Sistema ERP / DSS para Floricultura" width="100%" />
</p>

# A.F.A.S.P.
## Sistema ERP / DSS para Floricultura 🌸

---

## 1. Alcance

---

## Problemática y Enfoque

En la florícola P.T.S., las actividades de siembra, riego, cosecha, control de existencias y asignación de personal se manejaban de forma aislada. Esta falta de conexión provocaba decisiones de siembra sin respaldo histórico, cortes de flor que no cumplían con los estándares de exportación y desajustes constantes entre el inventario registrado y lo que realmente ocurría en los invernaderos.

Para resolver esto, **A.F.A.S.P.** unifica la operación en una arquitectura empresarial que abarca desde el registro diario hasta la estrategia gerencial. Funciona como un **TPS** al capturar las rutinas de campo en tiempo real, como un **MIS** al transformar esas transacciones en indicadores de supervisión, y como un **DSS** al utilizar el historial productivo para recomendar qué variedades conviene sembrar según la temporada y las condiciones del cultivo.

Al ser un **ERP**, los tres módulos principales comparten una única base de datos (`cluster0`) y se alimentan mutuamente sin necesidad de reingresar información. Cuando se aprueba una cosecha en Producción, el lote aparece automáticamente en Inventarios; cuando se registra una siembra, se descuentan los insumos correspondientes; y Recursos Humanos asigna al personal directamente sobre las mismas parcelas productivas.

El alcance de esta entrega comprende tres módulos operativos e integrados sobre MongoDB (`cluster0`). El módulo de **Producción** cubre el ciclo de cultivo desde la siembra hasta el corte y la evaluación de calidad, además de concentrar los indicadores gerenciales del módulo y el simulador de apoyo a decisiones sobre variedad a sembrar. El módulo de **Inventarios** administra entradas y salidas de insumos, mermas y lotes de producto terminado, junto con sus indicadores de existencias y pérdidas. El módulo de **Recursos Humanos** gestiona la asignación del personal a parcelas, las jornadas laborales y las métricas e indicaciones de redistribución de trabajadores.

* **Producción:** Aloja el módulo DSS del ERP.
* **Inventarios:** Sus indicadores MIS se centran en el monitoreo de stock y el control de pérdidas.
* **Recursos Humanos:** Usa herramientas DSS para redistribuir al personal según los picos de demanda.

El flujo principal que conecta al sistema sigue esta secuencia: la **siembra** consume insumos en Inventarios, pasa por el seguimiento de **riego** y **cosecha**, atraviesa el **control de calidad** y, si es aprobada, ingresa como **lote de producto terminado** en Inventarios para finalmente alimentar los reportes MIS y las recomendaciones del DSS. Los datos compartidos entre módulos se articulan mediante `Parcela.id` para ubicar personal y lotes de origen, `PROD-COS-<id_ciclo>` como enlace entre cosecha y lote terminado, y `PROD-SIEMBRA-<código>` como vínculo entre siembra y movimiento de inventario.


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

---


## Empresa

**Problema.** En la florícola P.T.S. la siembra, el riego, la cosecha, las existencias y el personal se llevaban por separado. Eso causa decisiones de siembra sin datos históricos, flores que se cosechan sin saber si cumplirán el estándar de exportación y existencias de insumos y producto que no coinciden con lo que ocurre en campo.

**Usuarios y necesidades de información.**

| Usuario | Opera / supervisa / decide | Información que necesita |
|---|---|---|
| Operario de campo | Opera | Qué parcelas sembrar/regar/cosechar; registrar tallos cortados |
| Supervisor de calidad | Supervisa | Lotes pendientes de evaluar; estándar de exportación; motivo de rechazos |
| Bodeguero | Opera | Insumos disponibles y lotes recibidos con su origen |
| Gerente de producción | Decide | % de calidad exportación, rendimiento por parcela, qué variedad sembrar |

**Por qué es un ERP.** Los tres módulos (Producción, Inventarios y RRHH) comparten una sola base de datos y se alimentan entre sí: una cosecha aprobada en Producción crea sin reingreso el lote en Inventarios; una siembra descuenta insumos en Inventarios; y RRHH asigna personal sobre las mismas parcelas de Producción. Un cambio en un área es visible de inmediato en las otras y los indicadores gerenciales se calculan sobre esos mismos registros, no sobre hojas aparte.

### Seguimiento de un dato de extremo a extremo (TPS → MIS → DSS)

Dato seguido: **los tallos cosechados de un ciclo** (ejemplo de prueba: 1 000 tallos de Rosa Freedom en *Invernadero Norte*).

1. **TPS – registro.** El operario registra la cosecha: `CicloCultivo.cantidad_tallos_cosechados = 1000` y se genera el ID de transacción `PROD-COS-<id_ciclo>`. El ciclo queda *Cosechado* (pendiente de calidad).
2. **TPS – regla y efecto entre módulos.** El supervisor evalúa longitud, color y forma. Si cumple, Producción invoca a Inventarios, que crea un `LoteProductoTerminado` con `codigo_lote = PROD-COS-<id_ciclo>` y `parcela_origen_id = Parcela.id`. Ese código es el vínculo con la transacción de origen: se ve en la pantalla de detalle del ciclo y en el panel de Inventarios. Si no cumple, el lote se descarta y **no** existe registro en Inventarios.
3. **MIS.** El `ControlCalidad` alimenta el indicador *% de calidad de exportación* y los tallos aprobados alimentan *rendimiento por parcela* (tallos/m²).
4. **DSS.** El mismo historial (tallos aprobados por m² y % de aprobación de cada variedad) es la entrada del simulador de siembra, que compara variedades y recomienda una.

**Efecto comprobado en el prototipo:** tras aprobar el lote, el stock de producto terminado en Inventarios aumenta en 1 000 tallos con el código de origen, el KPI de calidad se recalcula y el rendimiento histórico de la variedad cambia el resultado del DSS.

**Cómo se mediría el impacto en la empresa.** Indicador: *% de tallos descartados después de la cosecha* (y *ingreso por m²*). Datos necesarios: tallos cosechados vs. tallos aprobados por mes antes y después de usar el ERP, precio real de venta por tallo, costo de insumos por m² y horas de personal por parcela. Una baja sostenida del descarte y un aumento del ingreso por m² indicarían que la integración mejora las decisiones.

## 3. Módulo de Producción

Aplicación Django `produccion` (modelos en `produccion/models.py`, reglas puras en `produccion/logic.py`).

### Modelos
| Modelo | Campos principales |
|---|---|
| `Parcela` | nombre, ubicación, `tamano_m2` |
| `VariedadFlor` | `nombre_flor`, `tiempo_estimado_cosecha_dias`, `humedad_optima` |
| `CicloCultivo` | parcela, variedad, fecha_siembra, humedad_promedio, estado, `id_transaccion_siembra`, `cantidad_tallos_cosechados`, `id_transaccion_cosecha` |
| `RegistroRiego` | ciclo, fecha, litros, humedad_medida |
| `ControlCalidad` | ciclo, longitud_cm, color, forma, aprobado_exportacion, motivo_rechazo, fecha |

### Operaciones (TPS) y reglas de negocio
| Pantalla | Ruta | Regla / efecto |
|---|---|---|
| Registrar siembra | `/produccion/siembra/` | Opcionalmente consume un insumo: Inventarios valida existencia y **stock suficiente**; si rechaza, no se crea el ciclo. Guarda `id_transaccion_siembra`, que queda como `id_transaccion_origen` del movimiento en Inventarios. |
| Registrar riego | `/produccion/ciclos/<id>/riego/` | Litros > 0 y humedad 0–100 %; actualiza la humedad del ciclo. Solo ciclos en crecimiento. |
| Registrar cosecha | `/produccion/ciclos/<id>/cosecha/` | Tallos ≥ 1; fecha no anterior a la siembra; no se puede cosechar dos veces. Genera `PROD-COS-<id>`. |
| Control de calidad | `/produccion/ciclos/<id>/calidad/` | Estándar: longitud ≥ 60 cm, color sin decoloración/manchas, tallo no deforme. **Aprobado →** `LoteProductoTerminado` en Inventarios. **Rechazado →** ruta de excepción: lote descartado, motivo guardado, sin ingreso a Inventarios. |
| Detalle del ciclo | `/produccion/ciclos/<id>/` | Muestra la trazabilidad: ID de origen y el lote creado en Inventarios. |

### MIS — dos indicadores (`/produccion/mis/`, filtro por mes)
| Indicador | Fórmula | Período | Pregunta de gestión |
|---|---|---|---|
| % de flores de calidad exportación | `(lotes aprobados ÷ lotes evaluados) × 100` | Mensual | ¿Qué porcentaje de los lotes cosechados cumple el estándar de exportación? |
| Rendimiento por parcela | `tallos aprobados ÷ área de la parcela (m²)` | Mensual | ¿Cuántos tallos de calidad produce cada m² y qué parcela rinde más? |

### DSS — decisión de siembra (`/produccion/dss/`)
* **Decisión:** qué variedad de flor sembrar en una parcela.
* **Restricción:** la variedad debe cosecharse dentro de los *días disponibles* hasta la entrega.
* **Alternativas:** todas las variedades registradas (mínimo 2), con rendimiento (tallos/m²) y % de exportación **calculados de los lotes y controles de calidad del ERP** (si una variedad no tiene historial se usan valores base y se marca como "datos base").
* **Criterio:** `ingreso esperado = tallos esperados × % exportación × precio por tallo`, con `tallos esperados = rendimiento × área × factor de humedad` (sin penalización a ±10 puntos de la humedad óptima de la variedad; −1,5 % por punto fuera de ese rango).
* **Qué cambia al variar un supuesto:** al modificar la humedad, el precio o los días disponibles cambia la recomendación (incluso a *"Ninguna opción viable"*). Además se muestra una tabla de sensibilidad con la recomendación para humedades de 40 % a 90 %.

### Diagramas BPMN
**Producción:**
![BPMN Producción](produccion/docs/bpmn_produccion.png)

Responsables (carriles): operario de campo, supervisor de calidad y sistema ERP/Inventarios. Decisiones: *¿stock suficiente?* y *¿cumple estándar de exportación?*. **Rutas de excepción:** siembra rechazada por falta de stock y lote descartado por calidad. Fuente vectorial: `produccion/docs/bpmn_produccion.svg`.

**Inventarios — Movimientos de insumos y control de stock:**
![BPMN Inventarios](inventarios/bpmn_inventarios.jpg)

Responsables (carriles): **Bodega / Operador TPS**, **Sistema ERP (Django + MongoDB)** y **Gerencia (Panel MIS)**. El proceso inicia con una *solicitud de movimiento*.

1. **Registrar insumo o movimiento (TPS):** el bodeguero ingresa el insumo y la cantidad.
2. **Decisión – ¿Tipo de movimiento?** (compuerta exclusiva):
   * **Entrada por compra:** aumenta el stock del insumo.
   * **Salida a Producción / RR.HH.:** consumo de insumos, por ejemplo al registrar una siembra (`PROD-SIEMBRA-<código>` queda como `id_transaccion_origen`).
   * **Merma:** pérdida de insumo; la **justificación es obligatoria**.
3. **Decisión – ¿Stock suficiente?** (salidas y mermas):
   * **No (ruta de excepción) →** *Rechazar transacción y mostrar error*; el stock no cambia. **Fin: transacción rechazada.**
   * **Sí →** el flujo pasa al Sistema ERP.
4. **Sistema ERP:** *Actualizar stock en MongoDB* → *Registrar kardex inmutable* (`MovimientoInventario`, que no se edita ni se borra, para garantizar la trazabilidad).
5. **Decisión – ¿Stock ≤ mínimo?** **Sí →** *Activar alerta de stock crítico*. **No →** se continúa sin alerta.
6. **Gerencia (MIS):** en ambos casos se actualizan los KPIs de *valorización de inventario*, *stock crítico* y *merma*. **Fin: inventario auditado.**

**Recursos Humanos — Asignación de campo y registro de jornada:**
![BPMN Recursos Humanos](recursos_humanos/bpmn_rrhh.jpg)

Pool: *Gestión de Recursos Humanos*, con el carril **RRHH** como responsable del proceso. El área o parcela (Producción / Inventarios) actúa como participante externo y envía, mediante un flujo de mensaje, la **solicitud de asignación o de estado** que dispara el evento de inicio.

1. **Seleccionar empleado y parcela:** RRHH elige al trabajador y la parcela (`Parcela.id`) donde se necesita personal.
2. **Verificar disponibilidad y turno:** se comprueba que el empleado esté activo y que no tenga ya una asignación activa (regla TPS de la vista `asignar_parcela`, que evita la doble asignación).
3. **Decisión – ¿Empleado disponible?** (compuerta exclusiva):
   * **Sí →** *Asignar empleado a parcela/actividad* (crea la `AsignacionParcela`) → *Registrar jornada y actividad* (`RegistroJornada` con horas y tipo de actividad: siembra, riego o cosecha) → *Actualizar estado y trazabilidad en el ERP*, de modo que la asignación es visible para Producción y alimenta el panel MIS (`/recursos-humanos/kpi/`). **Fin: jornada registrada.**
   * **No (ruta de excepción) →** *Registrar conflicto de disponibilidad* → *Notificar rechazo* al usuario con el motivo; no se crea ninguna asignación. **Fin: no asignado.** Para reasignar a esa persona primero se debe *finalizar* su asignación activa (`/recursos-humanos/finalizar/<id>/`).

El resultado de este flujo es la entrada del DSS de RRHH (`/recursos-humanos/redistribucion/`), que separa al personal en *disponible* y *asignado* para apoyar la redistribución de trabajadores según los picos de demanda de las parcelas.

## 4. Modelo de datos

```mermaid
erDiagram
    Parcela ||--o{ CicloCultivo : "tiene"
    VariedadFlor ||--o{ CicloCultivo : "se siembra como"
    CicloCultivo ||--o{ RegistroRiego : "recibe"
    CicloCultivo ||--o{ ControlCalidad : "se evalúa en"
    Parcela ||--o{ AsignacionParcela : "recibe personal"
    Empleado ||--o{ AsignacionParcela : "trabaja en"
    Empleado ||--o{ RegistroJornada : "registra"
    CicloCultivo ||--o| LoteProductoTerminado : "id_transaccion_cosecha = codigo_lote"
    CicloCultivo ||--o{ MovimientoInventario : "id_transaccion_siembra = id_transaccion_origen"
    Insumo ||--o{ MovimientoInventario : "se mueve en"
```

**Identificadores y llaves compartidas entre módulos**

| Llave | Origen | Destino | Uso |
|---|---|---|---|
| `Parcela.id` (ObjectId) | Producción | `AsignacionParcela.parcela` (RRHH), `LoteProductoTerminado.parcela_origen_id` (Inventarios) | Ubicar personal y lotes por parcela |
| `CicloCultivo.id_transaccion_cosecha` (`PROD-COS-<id>`) | Producción | `LoteProductoTerminado.codigo_lote` | Vínculo cosecha → lote en Inventarios |
| `CicloCultivo.id_transaccion_siembra` (`PROD-SIEMBRA-<código>`) | Producción | `MovimientoInventario.id_transaccion_origen` | Vínculo siembra → consumo de insumo |

Colecciones MongoDB (base `cluster0`): `produccion_parcela`, `produccion_variedadflor`, `produccion_ciclocultivo`, `produccion_registroriego`, `produccion_controlcalidad` (Producción, vía Django) y `categoria_insumo`, `insumo`, `lote_producto_terminado`, `movimiento_inventario` (Inventarios).

## 5. Persistencia

Todo el flujo se guarda y consulta en **MongoDB Atlas**: Django usa `django-mongodb-backend` (Producción y RRHH) y Inventarios usa `mongoengine`; ambos apuntan a la misma base definida en `.env`.

## 6. Instrucciones de ejecución

Requisitos: Python 3.12+ y acceso a un cluster de MongoDB Atlas (en *Network Access* debe estar permitida tu IP).

```powershell
# 1. Entorno virtual e instalación de dependencias
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

# 2. Crear el archivo .env en la raíz (junto a manage.py)
#    MONGODB_URI=mongodb+srv://<usuario>:<clave>@<cluster>.mongodb.net/?retryWrites=true&w=majority
#    MONGODB_NAME=cluster0

# 3. Crear en MongoDB las colecciones de Django (incluye las de Producción)
python manage.py migrate

# 4. Cargar datos de prueba (idempotente)
python manage.py cargar_datos_prueba

# 5. Levantar el servidor
python manage.py runserver
```

Abrir http://127.0.0.1:8000/produccion/ . Pruebas automáticas de las reglas: `python manage.py test produccion`.

> `ModuleNotFoundError: No module named 'django_mongodb_backend'` significa que el entorno virtual no tiene las dependencias: ejecutar `pip install -r requirements.txt` con el entorno activado. Las colecciones de Producción y RRHH no existen hasta ejecutar `python manage.py migrate`.

## 7. Datos de prueba y casos a reproducir

El comando `cargar_datos_prueba` crea: parcelas *Invernadero Norte* (500 m²) y *Sur* (800 m²), variedades *Rosa Freedom* (90 días) y *Clavel Estándar* (70 días), un historial de 5 ciclos con controles de calidad, un ciclo listo para cosechar (`PROD-SIEMBRA-DEMO01`) e insumos `SEM-ROSA` (stock 500) y `SEM-POCO` (stock 5).

### Caso válido
1. `/produccion/siembra/`: parcela Norte, Rosa Freedom, insumo `SEM-ROSA`, cantidad 50. **Esperado:** mensaje de éxito con el ID `PROD-SIEMBRA-…`; en `/inventarios/` el stock de `SEM-ROSA` baja a 450 y aparece el movimiento con ese ID de origen.
2. En el panel de Producción, ciclo de demostración → **Cosechar** con 1000 tallos.
3. **Evaluar calidad** con 70 cm, Rojo, Recta. **Esperado:** "Lote aprobado"; el detalle muestra el lote `PROD-COS-<id>` con 1000 tallos y `/inventarios/` lo lista como producto terminado.
4. `/produccion/mis/` recalcula los dos indicadores; `/produccion/dss/` usa el nuevo historial.

### Caso de excepción
* **A (calidad):** cosechar otro ciclo y evaluar con 45 cm / Rojo / Recta. **Esperado:** mensaje de rechazo con el motivo, estado *Lote descartado*, **ningún** lote nuevo en Inventarios y el KPI de calidad baja.
* **B (stock):** siembra con insumo `SEM-POCO`, cantidad 50. **Esperado:** "Siembra rechazada por Inventarios: stock insuficiente"; no se crea el ciclo y el stock no cambia.

### Demostración del DSS
En `/produccion/dss/` elegir *Invernadero Norte*, humedad 75 %, precio 0.35, 100 días: se recomienda una variedad. Bajar la humedad a 40 %, o los días a 80, cambia la recomendación (con 60 días: *Ninguna opción viable*).

## 8. Interfaz y usabilidad

Barra lateral común a los tres módulos, submenú propio de Producción, mensajes de confirmación y error en cada operación, formularios con validación por campo, iconos junto al texto (no solo color) y enlace "Saltar al contenido".

## 9. Registro del equipo

| Integrante | Rol | Tareas asignadas | Aporte realizado | Evidencia |
|---|---|---|---|---|
| Madeleyne Garnica | Módulo de Producción | Modelos, TPS de siembra/riego/cosecha/calidad, integración con Inventarios, MIS, DSS, BPMN, pruebas | Todo el módulo `produccion/` y esta documentación | [`produccion/`](https://github.com/SilentAxuren/Proyecto/commits/main/produccion) |
| Andrés Illanes | Módulo de Inventarios | Insumos, stock, movimientos, recepción de lotes, MIS de stock y mermas | Módulo `inventarios/` | [`inventarios/`](https://github.com/SilentAxuren/Proyecto/commits/main/inventarios) |
| Jessica Basantes | Módulo de Recursos Humanos | Empleados, asignaciones, jornadas, layout global, MIS y DSS de personal | Módulo `recursos_humanos/` | [`recursos_humanos/`](https://github.com/SilentAxuren/Proyecto/commits/main/recursos_humanos) |

**Cómo se revisó e integró el trabajo.** Cada integrante trabajó en su rama (`feature/andres-inventarios`, `feature/made-produccion`, `feature/jess-rrhh`) y la integró a `main` mediante Pull Request revisado por otro compañero. Antes de iniciar cada bloque se hizo `git pull origin main`. Los puntos de integración (`inventarios/services.py` y la llave `parcela`) se acordaron entre módulos y se probaron ejecutando el caso válido y la excepción de la sección 7.
