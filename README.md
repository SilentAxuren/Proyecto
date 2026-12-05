# PROYECTO-FINAL
# P.T.S. (Post-Traumatic Stress)
> **Sistema Inteligente para Floricultura: Análisis Predictivo de Siembra, Riego y Cosecha**

---
![plantitas](https://store-images.s-microsoft.com/image/apps.44102.13809275933432181.8baaae2b-adcd-4d01-a3cc-44085cc4319b.f3eab179-4bc9-46ed-a69d-3eb991d0eb3e?w=562)
##  Descripción del Proyecto

El sector florícola requiere de un control preciso para garantizar la calidad y el rendimiento de los cultivos. **P.S.T.** es una solución tecnológica enfocada en resolver las principales problemáticas del proceso de cultivo de flores mediante el análisis predictivo y el monitoreo en tiempo real.

El sistema procesa datos históricos e hiperlocales (como humedad y tiempos óptimos de riego) para determinar las mejores ventanas de tiempo para la siembra, estimar los periodos de crecimiento y predecir el momento exacto de la recolección.
![siembra](https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSdp3FtzjbXiZwR38avi-pNTdiPwoBzL0wwcHNgjVtIlLOyEFNKIzfX0xHI&s=10)

---

## Problemática y Solución

* **Problemática:** La variabilidad climática y el manejo empírico de tiempos de riego y siembra pueden afectar la forma de la flor, retrasar cosechas o desaprovechar las épocas de mayor demanda en el mercado.
* **Solución Propuesta:** Un sistema integral que combina parámetros en tiempo real con modelos predictivos basándose en datos históricos, optimizando el uso de recursos y mejorando la toma de decisiones.

---

##  Características Principales

* ** Gestión de Lotes y Siembra:** Seguimiento detallado de parcelas, variedades de flor y calendarios de siembra.
* ** Monitoreo de Humedad y Riego:** Control en tiempo real de los niveles de humedad idóneos e indicadores para programar ciclos de riego eficientes.
* ** Análisis Predictivo:** Estimación del crecimiento y del tiempo exacto de recolección según el historial climático y del suelo.
* ** Control de Calidad y Mercado:** Registro de las especificaciones requeridas de la flor (morfología/forma deseada) alineadas con las tendencias y temporadas de mayor demanda del mercado.
* ** Historial, Reportes y Bitácoras:** Generación de informes analíticos para evaluar el desempeño de campañas anteriores y tomar acciones preventivas.

---

##  Tecnologías Utilizadas

* **Lenguaje:** *(Ejemplo: Python / Java / C#)*
* **Base de Datos:** *(Ejemplo: PostgreSQL / MySQL / MongoDB)*
* **Frontend:** *(Ejemplo: React / Angular / HTML-CSS-JS)*
* **Herramientas de Análisis:** *(Librerías de ML / Análisis de Datos si aplica)*

---

##  Requisitos e Instalación

### Prerrequisitos
* Tener instalado *(mencionar lenguajes o runtime, ej: Python 3.x, Node.js)*.
* Base de datos configurada.

### Pasos de Instalación
1. **Clonar el repositorio:**
   ```bash
   git clone [https://github.com/tu-usuario/PST-Floricultura.git](https://github.com/tu-usuario/PST-Floricultura.git)


### Modulo de Producción
* *En este modulo se crearon modeloa para gestionar de forma integral el ciclo agrícola de la florícola (`Parcela`, `VariedadFlor`, `CicloCultivo` y `ControlCalidad`), permitiendo dar trazabilidad desde la siembra hasta la inspección previa a la exportación.

**Problemática que resuelve:**
La falta de un registro centralizado sobre las condiciones ambientales (como el porcentaje de humedad promedio) y los tiempos estimados de cosecha por variedad de flor genera pérdidas por riego inadecuado, retrasos en la planificación de cortes y mermas en la calidad de exportación.

**Reglas de negocio principales:**
1. **Asignación de cultivo:** Todo `CicloCultivo` debe estar vinculado obligatoriamente a una `Parcela` y a una `VariedadFlor` específica.
2. **Monitoreo ambiental:** Cada ciclo registra la fecha de siembra, el porcentaje de humedad promedio y su estado actual (`En crecimiento`, `Cosechado`, etc.).
3. **Estándar de exportación:** Para que un lote pase el `ControlCalidad` y sea marcado como aprobado para exportación (`aprobado_exportacion`), se evalúa la longitud del tallo en centímetros y el color según los estándares de la variedad.