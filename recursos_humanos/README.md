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
