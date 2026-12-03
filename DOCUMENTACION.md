# Sistema de Reservas del Hotel Aurora

| Dato | Valor |
|---|---|
| Proyecto | Sistema de reservas y recepción para un hotel pequeño (10 habitaciones) |
| Versión | 1.0 |
| Lenguaje | Python 3.10 o superior |
| Interfaz | Gráfica con tkinter (ventana con menú lateral, tablas y gráfica; todo dibujado con código, sin imágenes) |
| Base de datos | SQLite (módulo `sqlite3` de la biblioteca estándar) |
| Librerías externas | Ninguna: `tkinter` y `sqlite3` vienen con Python (por eso no incluye `requirements.txt`) |
| Entrega | Viernes 4 de diciembre de 2026, 18:00 |

---

## 1. Descripción

El Hotel Aurora es un hotel pequeño con 10 habitaciones de tres tipos (sencilla, doble y suite). Este sistema lo usa el personal de recepción para atender a los huéspedes: registrarlos, ver qué habitaciones están libres en unas fechas, hacer y cancelar reservas, recibir a los huéspedes (check-in), cobrar y despedirlos (check-out). También calcula el precio de cada estancia con descuento por cupón e IVA y muestra un reporte de ocupación por día.

Todo el sistema se maneja desde una ventana: primero la pantalla de acceso y después un menú lateral con las secciones Panel, Huéspedes, Disponibilidad, Nueva reserva, Estancias y cobros y Reportes. El panel muestra la ocupación del día y un mapa de colores de las habitaciones (verde libre, ámbar reservada, rojo ocupada). Los datos se guardan en un archivo SQLite (`hotel.db`) que se crea solo la primera vez que se ejecuta.

## 2. Objetivo y alcance

**Objetivo:** que recepción pueda llevar el control de las reservas y los cobros de un día normal sin hojas de cálculo ni papel, respetando las reglas del hotel (sin dobles reservas, capacidad, cancelaciones y cobros).

**Dentro del alcance:**
- Inicio de sesión de recepción con bloqueo por intentos fallidos.
- Registro y búsqueda de huéspedes.
- Disponibilidad de habitaciones por fechas y número de huéspedes.
- Alta, cancelación, check-in y check-out de reservas.
- Cálculo de subtotal, descuento por cupón, IVA y total.
- Registro de pagos y control del saldo pendiente.
- Reporte de ocupación por día y listado de reservas por estado.

**Fuera del alcance (esta versión):**
- Requisitos no funcionales (rendimiento, disponibilidad, accesibilidad).
- Reservas en línea por parte del huésped.
- Facturación fiscal, reembolsos y múltiples usuarios con distintos roles.
- Edición de una reserva ya creada (se cancela y se crea otra).

## 3. Actores

| Actor | Descripción |
|---|---|
| Recepcionista | Persona del hotel que inicia sesión y opera todo el sistema. Es el único actor que usa el programa. |
| Huésped | Cliente del hotel. No usa el sistema; sus datos los captura recepción. |

## 4. Tecnología y cómo ejecutar

1. Tener Python 3.10 o superior con `tkinter` (viene incluido en las instalaciones normales de Python para Windows y macOS; en algunas distribuciones de Linux se instala aparte como `python3-tk`).
2. Abrir una terminal en la carpeta del proyecto.
3. Ejecutar `python main.py`. Se abre la ventana del sistema.
4. Iniciar sesión con el usuario `recepcion` (la contraseña de la cuenta está en `config.py`).
5. Moverse con el menú lateral. Los mensajes de éxito (verde) o de error (rojo) aparecen en la esquina superior derecha.

Las fechas se escriben siempre como **AAAA-MM-DD** (por ejemplo, `2026-12-10`). La base de datos `hotel.db` se crea sola en la carpeta desde donde se ejecuta el programa.

## 5. Estructura del proyecto

| Archivo | Responsabilidad |
|---|---|
| `main.py` | Punto de entrada: abre la base de datos y lanza la ventana. |
| `interfaz.py` | Ventana principal, pantalla de acceso, menú lateral, cambio de sección y mensajes flotantes. |
| `paginas.py` | Las seis secciones del menú: Panel, Huéspedes, Disponibilidad, Nueva reserva, Estancias y cobros y Reportes. |
| `estilos.py` | Colores, fuentes, botones, tablas, tarjetas y el dibujo del amanecer hecho con código. |
| `config.py` | Constantes del hotel: IVA, límites de noches, cobro mínimo, descuento máximo, estados y cuenta de recepción. |
| `database.py` | Conexión SQLite, creación de tablas, habitaciones iniciales y consultas de huéspedes, habitaciones y reservas. |
| `reservas.py` | Reglas de las reservas: fechas, disponibilidad, alta, cancelación, check-in, pagos y check-out. |
| `tarifas.py` | Precio por noche, cupones de descuento, IVA y total. |
| `usuarios.py` | Inicio de sesión y bloqueo por intentos fallidos. |
| `reportes.py` | Ocupación por día y por rango, resumen del panel, estado de las habitaciones y reservas con saldo. |
| `utilidades.py` | Lectura de fechas, validación de correo y teléfono y formato de moneda. |
| `DOCUMENTACION.md` | Este documento. |

## 6. Modelo de datos

| Tabla | Campos principales |
|---|---|
| `habitaciones` | `numero` (clave), `tipo`, `capacidad` |
| `huespedes` | `id` (clave), `nombre`, `telefono`, `correo` |
| `reservas` | `id` (clave), `huesped_id`, `habitacion`, `entrada`, `salida`, `personas`, `estado`, `cupon`, `subtotal`, `descuento`, `iva`, `total` |
| `pagos` | `id` (clave), `reserva_id`, `monto`, `metodo`, `fecha` |

**Estados de una reserva:** `CONFIRMADA` → `EN_CURSO` (check-in) → `FINALIZADA` (check-out). Una reserva `CONFIRMADA` también puede pasar a `CANCELADA`.

**Datos iniciales:**

| Habitaciones | Tipo | Capacidad | Precio por noche |
|---|---|---|---|
| 101, 102, 103 | Sencilla | 1 persona | $800.00 |
| 201, 202, 203, 204 | Doble | 2 personas | $1,200.00 |
| 301, 302, 303 | Suite | 4 personas | $2,500.00 |

| Cupón | Descuento |
|---|---|
| `VERANO10` | 10 % del subtotal |
| `BIENVENIDA` | 5 % del subtotal, hasta $200.00 |
| `SUPER50` | 50 % del subtotal (el límite de la regla de descuento máximo lo reduce) |

## 7. Glosario

| Término | Significado |
|---|---|
| Check-in | Registro de llegada del huésped; la reserva pasa a `EN_CURSO`. |
| Check-out | Registro de salida del huésped; la reserva pasa a `FINALIZADA`. |
| Subtotal | Noches × precio por noche, antes de descuento e IVA. |
| Saldo pendiente | Total de la reserva menos la suma de los pagos registrados. |
| Reserva activa | Reserva en estado `CONFIRMADA` o `EN_CURSO`. |
| Traslape | Dos reservas de la misma habitación cuyas fechas se cruzan. |

---

## 8. Reglas de negocio

- RN-01: Ningún cobro puede ser menor a 10 pesos, salvo el cobro que liquida un saldo pendiente menor a esa cantidad.
- RN-02: Una habitación no puede tener dos reservas activas con fechas que se traslapan; la fecha de salida de una reserva puede ser la fecha de entrada de otra.
- RN-03: La fecha de salida debe ser posterior a la fecha de entrada y la estancia debe durar entre 1 y 30 noches.
- RN-04: Si una reserva se cancela con menos de 24 horas de anticipación a su fecha de entrada, se debe cobrar como penalización el precio de la primera noche.
- RN-05: El número de huéspedes de una reserva no puede ser mayor a la capacidad de la habitación.
- RN-06: El descuento total de una reserva no puede ser mayor al 30 % del subtotal.
- RN-07: El IVA es del 16 % y se calcula sobre el subtotal menos el descuento.
- RN-08: El check-in solo se permite en reservas confirmadas, desde la fecha de entrada y antes de la fecha de salida.
- RN-09: No se puede hacer check-out mientras exista saldo pendiente.
- RN-10: Después de 3 intentos fallidos de inicio de sesión del mismo usuario, el usuario queda bloqueado mientras el programa siga en ejecución.
- RN-11: Un cobro no puede ser mayor al saldo pendiente de la reserva.
- RN-12: Solo se pueden cancelar las reservas en estado CONFIRMADA.
- RN-13: El teléfono del huésped debe tener exactamente 10 dígitos y el correo debe tener un formato válido.
- RN-14: No se pueden registrar cobros en reservas canceladas o finalizadas.

## 9. Requisitos funcionales

- RF-01: El sistema debe permitir iniciar sesión al personal de recepción con usuario y contraseña.
- RF-02: El sistema debe registrar huéspedes con nombre, teléfono y correo.
- RF-03: El sistema debe buscar huéspedes por una parte de su nombre.
- RF-04: El sistema debe consultar las habitaciones disponibles para un rango de fechas y un número de huéspedes.
- RF-05: El sistema debe crear reservas asignando una habitación a un huésped para un rango de fechas.
- RF-06: El sistema debe calcular el subtotal, el descuento, el IVA y el total de cada reserva.
- RF-07: El sistema debe aplicar un cupón de descuento a una reserva al crearla.
- RF-08: El sistema debe cancelar reservas confirmadas.
- RF-09: El sistema debe registrar el check-in de una reserva confirmada.
- RF-10: El sistema debe registrar los cobros de una reserva con su monto y método de pago.
- RF-11: El sistema debe registrar el check-out de una estancia en curso.
- RF-12: El sistema debe mostrar el porcentaje de ocupación de cada día en un rango de fechas.
- RF-13: El sistema debe listar las reservas de un estado elegido.

Los requisitos no funcionales no se incluyen en esta versión.

---

## 10. Casos de uso

### CU-01 · Iniciar sesión
- **Actor:** Recepcionista.
- **Precondición:** El programa está abierto en la pantalla de acceso.
- **Flujo principal:**
  1. El sistema muestra la pantalla de acceso con usuario y contraseña.
  2. La recepcionista los escribe.
  3. El sistema los valida y abre la ventana principal con el menú lateral.
- **Flujos alternos:**
  - A1. Si los datos son incorrectos, el sistema muestra los intentos restantes y deja la pantalla de acceso abierta.
  - A2. Si se llega a 3 intentos fallidos, el sistema bloquea al usuario y muestra el mensaje «Usuario bloqueado por demasiados intentos fallidos.».
- **Postcondición:** La recepcionista tiene acceso al menú.
- **Relacionado con:** RF-01, RN-10.

### CU-02 · Registrar huésped
- **Actor:** Recepcionista.
- **Precondición:** Sesión iniciada.
- **Flujo principal:**
  1. La recepcionista abre la sección «Huéspedes».
  2. En el formulario «Registrar huésped» captura nombre completo, teléfono y correo y pulsa el botón.
  3. El sistema valida los datos, guarda al huésped y muestra su id.
- **Flujos alternos:**
  - A1. Si el nombre está vacío, el teléfono no tiene 10 dígitos o el correo no es válido, el sistema muestra el motivo y no guarda nada.
- **Postcondición:** El huésped queda registrado con un id.
- **Relacionado con:** RF-02, RN-13.

### CU-03 · Buscar huésped
- **Actor:** Recepcionista.
- **Precondición:** Sesión iniciada.
- **Flujo principal:**
  1. La recepcionista abre la sección «Huéspedes» y escribe una parte del nombre en el buscador.
  2. El sistema muestra en la tabla id, nombre, teléfono y correo de cada coincidencia (con el buscador vacío muestra a todos).
- **Flujos alternos:**
  - A1. Si no hay coincidencias, la tabla queda vacía y el contador indica 0 huéspedes encontrados.
- **Postcondición:** Ninguna (solo consulta).
- **Relacionado con:** RF-03.

### CU-04 · Consultar disponibilidad
- **Actor:** Recepcionista.
- **Precondición:** Sesión iniciada.
- **Flujo principal:**
  1. La recepcionista abre la sección «Disponibilidad».
  2. Captura fecha de entrada, fecha de salida y número de huéspedes y pulsa «Buscar habitaciones».
  3. El sistema muestra las habitaciones libres con su tipo, capacidad, precio por noche y subtotal estimado.
- **Flujos alternos:**
  - A1. Si las fechas no son válidas (salida no posterior a entrada o más de 30 noches), el sistema muestra el motivo.
  - A2. Si no hay habitaciones libres, el sistema muestra el mensaje «No hay habitaciones disponibles.».
- **Postcondición:** Ninguna (solo consulta).
- **Relacionado con:** RF-04, RN-02, RN-03.

### CU-05 · Crear reserva
- **Actor:** Recepcionista.
- **Precondición:** El huésped está registrado (CU-02).
- **Flujo principal:**
  1. La recepcionista abre la sección «Nueva reserva».
  2. Elige el huésped y la habitación en las listas, captura las fechas, el número de huéspedes y, si hay, un cupón.
  3. Puede pulsar «Calcular precio» para ver el resumen (noches, subtotal, descuento, IVA y total).
  4. Al pulsar «Crear reserva», el sistema valida los datos, guarda la reserva en estado CONFIRMADA y muestra su número y el total.
- **Flujos alternos:**
  - A1. Si las fechas no son válidas, el sistema lo indica y no crea la reserva.
  - A2. Si no se eligió huésped o habitación, el sistema lo indica.
  - A3. Si la habitación ya está reservada en esas fechas, el sistema lo indica.
  - A4. Si el cupón no existe, la reserva se crea sin descuento.
- **Postcondición:** Existe una reserva CONFIRMADA con su total.
- **Relacionado con:** RF-05, RF-06, RF-07, RN-02, RN-03, RN-05, RN-06, RN-07.

### CU-06 · Cancelar reserva
- **Actor:** Recepcionista.
- **Precondición:** Existe la reserva.
- **Flujo principal:**
  1. La recepcionista abre la sección «Estancias y cobros», elige la reserva en la tabla y pulsa «Cancelar reserva».
  2. El sistema pide confirmación, verifica que esté CONFIRMADA y la cambia a CANCELADA.
- **Flujos alternos:**
  - A1. Si la reserva no existe o no está CONFIRMADA, el sistema lo indica y no cambia nada.
  - A2. Si faltan menos de 24 horas para la fecha de entrada, el sistema debe cobrar la primera noche como penalización.
- **Postcondición:** La reserva queda CANCELADA y su habitación vuelve a estar libre.
- **Relacionado con:** RF-08, RN-04, RN-12.

### CU-07 · Realizar check-in
- **Actor:** Recepcionista.
- **Precondición:** Existe una reserva CONFIRMADA.
- **Flujo principal:**
  1. La recepcionista abre «Estancias y cobros», elige la reserva en la tabla y pulsa «Check-in».
  2. El sistema verifica el estado y que la fecha de hoy esté entre la entrada y la salida.
  3. El sistema cambia la reserva a EN_CURSO.
- **Flujos alternos:**
  - A1. Si la reserva no está CONFIRMADA o hoy está fuera de las fechas, el sistema lo indica.
- **Postcondición:** La reserva queda EN_CURSO.
- **Relacionado con:** RF-09, RN-08.

### CU-08 · Registrar pago
- **Actor:** Recepcionista.
- **Precondición:** Existe una reserva que no está cancelada ni finalizada.
- **Flujo principal:**
  1. En «Estancias y cobros», la recepcionista elige la reserva en la tabla, escribe el monto, elige el método y pulsa «Registrar pago».
  2. El sistema valida el monto contra el saldo pendiente y guarda el pago.
- **Flujos alternos:**
  - A1. Si el monto es menor a 10 pesos (y no liquida el saldo), el sistema lo rechaza.
  - A2. Si el monto es mayor al saldo pendiente, el sistema lo rechaza.
  - A3. Si la reserva está cancelada o finalizada, el sistema lo rechaza.
- **Postcondición:** El saldo pendiente de la reserva disminuye.
- **Relacionado con:** RF-10, RN-01, RN-11, RN-14.

### CU-09 · Realizar check-out
- **Actor:** Recepcionista.
- **Precondición:** La reserva está EN_CURSO.
- **Flujo principal:**
  1. En «Estancias y cobros», la recepcionista elige la reserva en la tabla y pulsa «Check-out».
  2. El sistema pide confirmación y verifica que no haya saldo pendiente.
  3. El sistema cambia la reserva a FINALIZADA.
- **Flujos alternos:**
  - A1. Si hay saldo pendiente, el sistema muestra cuánto falta y no hace el check-out; se continúa con CU-08.
  - A2. Si la reserva no está EN_CURSO, el sistema lo indica.
- **Postcondición:** La reserva queda FINALIZADA.
- **Relacionado con:** RF-11, RN-09.

### CU-10 · Consultar reporte de ocupación
- **Actor:** Recepcionista.
- **Precondición:** Sesión iniciada.
- **Flujo principal:**
  1. La recepcionista abre la sección «Reportes» y escribe fecha inicial y final.
  2. El sistema muestra una gráfica de barras con el porcentaje de cada día y una tabla con las habitaciones ocupadas o reservadas.
- **Flujos alternos:**
  - A1. Si la fecha final es anterior a la inicial o el rango supera 31 días, el sistema lo indica.
- **Postcondición:** Ninguna (solo consulta).
- **Relacionado con:** RF-12.

### CU-11 · Listar reservas por estado
- **Actor:** Recepcionista.
- **Precondición:** Sesión iniciada.
- **Flujo principal:**
  1. La recepcionista abre «Estancias y cobros» y elige un estado en el filtro.
  2. El sistema muestra en la tabla id, huésped, habitación, fechas, estado, total y saldo de cada reserva en ese estado (la opción TODAS muestra todas).
- **Flujos alternos:**
  - A1. Si no hay reservas en ese estado, la tabla queda vacía.
- **Postcondición:** Ninguna (solo consulta).
- **Relacionado con:** RF-13.

## 11. Trazabilidad

| Caso de uso | Requisitos funcionales | Reglas de negocio | Archivo principal |
|---|---|---|---|
| CU-01 | RF-01 | RN-10 | `usuarios.py`, `interfaz.py` |
| CU-02 | RF-02 | RN-13 | `paginas.py`, `utilidades.py` |
| CU-03 | RF-03 | — | `database.py`, `paginas.py` |
| CU-04 | RF-04 | RN-02, RN-03 | `reservas.py` |
| CU-05 | RF-05, RF-06, RF-07 | RN-02, RN-03, RN-05, RN-06, RN-07 | `reservas.py`, `tarifas.py` |
| CU-06 | RF-08 | RN-04, RN-12 | `reservas.py` |
| CU-07 | RF-09 | RN-08 | `reservas.py` |
| CU-08 | RF-10 | RN-01, RN-11, RN-14 | `reservas.py` |
| CU-09 | RF-11 | RN-09 | `reservas.py` |
| CU-10 | RF-12 | — | `reportes.py`, `paginas.py` |
| CU-11 | RF-13 | — | `reportes.py`, `paginas.py` |

## 12. Ejemplo de cálculo

Una habitación doble por 3 noches con el cupón `VERANO10`:

| Concepto | Cálculo | Monto |
|---|---|---|
| Subtotal | 3 × $1,200.00 | $3,600.00 |
| Descuento | 10 % de $3,600.00 | $360.00 |
| IVA | 16 % de ($3,600.00 − $360.00) | $518.40 |
| **Total** | | **$3,758.40** |

---

## 13. Defectos sembrados (para comprobar el viernes que la plataforma los encuentra)

Los números de línea corresponden a esta versión del código.

| # | Tipo | Defecto | Archivo y línea |
|---|---|---|---|
| 1 | Seguridad | Contraseña de recepción escrita en el código | `config.py`, línea 17 (`CONTRASENA_RECEPCION`); se compara en texto plano en `usuarios.py`, línea 15 |
| 2 | Seguridad | Uso de `eval` sobre una fórmula de cupón | `tarifas.py`, línea 29 (`calcular_descuento`) |
| 3 | Seguridad | Consulta SQL armada con `+` (inyección SQL) | `database.py`, línea 76 (`buscar_huesped_por_nombre`) |
| 4 | Buenas prácticas | Función que nadie usa | `utilidades.py`, línea 29 (`formatear_moneda_usd`) |
| 5 | Buenas prácticas | `except` vacío que oculta errores | `reportes.py`, línea 27 (`ocupacion_por_rango`) |
| 6 | Buenas prácticas | Importación que no se usa (`import os`) | `main.py`, línea 2 |
| 7 | Regla de negocio | No cumple RN-04: al cancelar con menos de 24 horas no se cobra la penalización de la primera noche | `reservas.py`, líneas 63 a 72 (`cancelar_reserva`) |
| 8 | Regla de negocio | No cumple RN-05: no se valida que el número de huéspedes quepa en la habitación | `reservas.py`, líneas 37 a 61 (`crear_reserva`) |

Cómo comprobar los defectos de regla de negocio desde la ventana:
- Defecto 7: en «Nueva reserva», crear una reserva que empiece hoy; en «Estancias y cobros», elegirla y pulsar «Cancelar reserva». No se genera ningún cobro de penalización.
- Defecto 8: en «Nueva reserva», elegir la habitación 101 (sencilla, capacidad 1) con 4 huéspedes y pulsar «Crear reserva». El sistema la acepta.
