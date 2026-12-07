## Módulo: Recursos Humanos (RRHH)

**Responsable:** Jessica Basantes
**Stack:** Django + MongoDB (django-mongodb-backend)

### Descripción
Gestiona el personal de la empresa P.T.S.: empleados, cargos, asignación de
personal a parcelas de cultivo y registro de jornadas de trabajo.

### Modelos
- **Cargo**: puesto de trabajo (ej. Supervisor de campo).
- **Empleado**: datos del trabajador, cédula, cargo, fecha de ingreso, estado activo.
- **AsignacionParcela**: vincula un empleado a una parcela de producción.
- **RegistroJornada**: horas trabajadas por empleado, por tipo de actividad (riego, siembra, cosecha).

### TPS (Transaction Processing System)
Vista `asignar_parcela`: valida que un empleado no tenga ya una asignación
activa antes de crear una nueva, evitando doble asignación.

### MIS (Management Information System)
Vista `panel_kpi`: muestra indicadores clave — empleados activos, total de
horas trabajadas registradas y asignaciones activas.

### DSS (Decision Support System)
Vista `redistribucion_personal`: separa a los empleados en "disponibles"
(sin asignación activa) y "asignados", para apoyar decisiones de
redistribución de personal.

### Diagrama BPMN
![Proceso RRHH](bpmn_rrhh.jpg)

### Rutas principales
| Ruta | Función |
|---|---|
| `/recursos-humanos/` | Lista de empleados |
| `/recursos-humanos/registrar/` | Registrar jornada |
| `/recursos-humanos/asignar/` | Asignar empleado a parcela |
| `/recursos-humanos/kpi/` | Panel de indicadores (MIS) |
| `/recursos-humanos/redistribucion/` | Redistribución de personal (DSS) |

## Actualizaciones recientes (RRHH)

- **Dashboard de inicio** (`/recursos-humanos/`): resume KPI, recomendacion DSS y actividad reciente al entrar al modulo. La lista de empleados se movio a `/recursos-humanos/empleados/`.
- **Cargos**: ahora se crean y editan desde la propia interfaz (`/recursos-humanos/cargos/`), sin depender del admin de Django.
- **Validacion de cedula ecuatoriana**: el formulario de empleados valida 10 digitos y el digito verificador real (algoritmo modulo 10), no solo el formato.
- **Calendarios interactivos**: todos los campos de fecha (ingreso, jornada, asignacion) usan el selector nativo del navegador.
- **Finalizar asignacion**: desde la lista de empleados se puede cerrar una asignacion activa (`activa=False`) para poder reasignar a esa persona a otra parcela, sin tocar la base de datos manualmente.
- **Accesibilidad**: skip-link, foco visible, iconos + texto (nunca solo color) para errores y recomendaciones, pensado para usuarios con baja vision o daltonismo.

### Rutas actualizadas

| Ruta | Vista | Descripcion |
|---|---|---|
| `/recursos-humanos/` | `dashboard_inicio` | Dashboard de inicio (KPI + DSS + actividad reciente) |
| `/recursos-humanos/empleados/` | `lista_empleados` | Listado de empleados y parcela asignada |
| `/recursos-humanos/crear/` | `crear_empleado` | Alta de empleado (con validacion de cedula) |
| `/recursos-humanos/cargos/` | `crear_cargo` | Alta y listado de cargos |
| `/recursos-humanos/cargos/editar/<id>/` | `editar_cargo` | Edicion de un cargo |
| `/recursos-humanos/registrar/` | `registrar_actividad` | Registro de jornada (TPS) |
| `/recursos-humanos/asignar/` | `asignar_parcela` | Asignacion de empleado a parcela (TPS) |
| `/recursos-humanos/finalizar/<id>/` | `finalizar_asignacion` | Cierra una asignacion activa |
| `/recursos-humanos/kpi/` | `panel_kpi` | Panel de indicadores (MIS) |
| `/recursos-humanos/redistribucion/` | `redistribucion_personal` | Apoyo a decisiones (DSS) |
| `/recursos-humanos/historial/` | `historial_jornadas` | Historial de jornadas (reportes) |
