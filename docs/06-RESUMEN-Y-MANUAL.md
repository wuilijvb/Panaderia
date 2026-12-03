# Miga: resumen y guía de entrega

Actualización: 3 de diciembre de 2026. Aplicación académica local PHP/SQLite.

### Presentación visual actualizada

La caja incluye ocho imágenes fotorrealistas ilustrativas generadas por IA,
con miniaturas en Productos e Inventario. La portada y el acceso usan una nueva
imagen de panadería; los colores, las tarjetas y los controles conservan una
paleta cálida de crema, café y terracota. Los archivos están optimizados en WebP
y se sirven localmente desde `assets/bread/`. La procedencia y prompts se
documentan en `assets/bread/README.md`.

Se revisó la caja en 1440 y 390 píxeles de ancho, sin desbordamiento horizontal.
Las ocho imágenes cargaron correctamente. La búsqueda de conchas mostró dos
productos y agregar una concha de vainilla calculó $14.00 en el carrito; después
se vació el carrito sin registrar una venta ni modificar inventario.

Miga organiza la caja de una panadería: productos y categorías, usuarios con
roles, clientes y puntos, carrito, efectivo y registro de tarjeta, ticket,
cancelaciones, inventario, producción, merma, auditoría, gráficas y reportes.
La tarjeta se registra como método, sin efectuar cargos bancarios.

## Qué se completó en esta actualización

- Horneado diario con actualización atómica del inventario y responsable.
- Cierre diario único: todo el stock restante, incluso de productos inactivos,
  se considera pan perecedero y se registra como merma con un ajuste negativo.
- Reporte por fechas con piezas horneadas, vendidas y desperdiciadas, y stock actual.
- Bloqueo de cambios de inventario y ventas después del cierre; al cambiar de
  fecha en America/Mexico_City se abre un nuevo día. No hay reapertura manual.
  Tampoco se cancelan ventas de días cerrados, para no reintroducir pan descartado.
- El cajero solo puede listar sus ventas y consultar sus tickets.
- Perfil de consulta, filtro de existencias funcional y rollback SQLite corregido.
- Semillas SQL independientes, pruebas HTTP reproducibles y lanzador para Windows.

## Ejecutar el ZIP

Extrae la carpeta panaderia completa. Con XAMPP, ubícala en htdocs y abre su URL
después de activar Apache. Otra opción: doble clic en INICIAR.cmd (busca PHP en
PATH y ubicaciones habituales de XAMPP), o `php -S 127.0.0.1:8087 router.php`.
Abre http://127.0.0.1:8087/. Requiere PHP 8.1+, PDO SQLite y mbstring.

Para abrirla específicamente con XAMPP, usa **ABRIR-XAMPP.cmd**. El lanzador
resuelve la URL de la carpeta dentro de htdocs; en esta instalación corresponde
a http://localhost/hotel/panaderia/. Es necesario activar únicamente Apache.
La aplicación continúa utilizando SQLite; no requiere MySQL ni importar una BD
en phpMyAdmin. La interfaz llama a `api.php?resource=...` y no depende de la
reescritura de URL para conectarse a la API.

Verificación XAMPP (03/12/2026): Apache 2.4.58/PHP 8.2.12, HTML/API/CSS/WebP con
respuesta 200; archivos privados de data, .env, tests y output bloqueados con 403.
Se verificó una sesión existente y el catálogo con ocho imágenes cargadas en
`http://127.0.0.1/hotel/panaderia/` (Apache, sin el puerto 8087).
La suite aislada ahora contiene 37 comprobaciones aprobadas, incluida la API directa.

El ZIP no contiene la BD privada: el primer acceso inicializa tablas y panes
de demostración y pide crear administrador con una contraseña de 12 caracteres
como mínimo. No existe una contraseña predeterminada. Desde Usuarios crea un
cajero para demostrar los permisos. Conserva tus credenciales.

## Recorrido de uso

1. Administrador: configura productos, categorías y mínimo de stock.
2. Producción y merma: registra producto y piezas horneadas; suma existencias.
3. Caja: busca pan, agrega piezas, elige cliente opcional, registra efectivo o
   tarjeta y cobra. Muestra ticket; la venta descuenta inventario.
4. Ventas: consulta ticket. Solo administrador cancela con motivo antes del cierre.
5. Inventario: consulta entradas, ajustes y movimientos de venta/cancelación.
6. Reportes/Tablero: selecciona fechas para ventas, productos y gráficas.
7. Producción y merma: revisa el reporte y cierra el día únicamente cuando termines;
   confirma que se descartarán TODAS las existencias. El cierre es irreversible.
8. Actividad: consulta quién realizó operaciones sensibles. Mi perfil muestra la
   identidad actual; los datos de cuentas se editan desde Usuarios por administración.

Las piezas vendidas pueden incluir stock inicial o ajustes, así que producido no
tiene por qué ser igual a vendido + merma. Stock actual es la existencia al consultar,
no la existencia histórica de la fecha seleccionada. No se manejan lotes ni caducidades.

## Validación real

Se ejecutaron 36 comprobaciones HTTP con un servidor PHP real y una BD temporal:
autenticación, CSRF, permisos, producción, venta, importes, idempotencia,
insuficiencia de stock/efectivo, ventas propias, cancelación, fallo intermedio,
rollback, reportes, merma exacta, cierre único y salida de sesión.

Repetir con `python tests/integration.py RUTA_A_PHP`. No modifica la BD local.
Se comprueba la reversión provocando un error SQLite al insertar el movimiento de
venta después de haber guardado cabecera y partida. El test exige revertir todo.

La pantalla de login fue abierta y revisada en el navegador. La aceptación visual
de todas las pantallas autenticadas en laptop/tablet/celular, la revisión por otro
integrante y las evidencias académicas de colaboración quedan a cargo del equipo.
Este resumen no acredita capturas ni aportaciones de integrantes que no se verificaron.
El PDF académico final y los wireframes solicitados por el docente no están incluidos.

## Archivos y Git

El paquete incluye código, estilos, recursos de plantilla, esquema, semillas,
documentación, pruebas e instrucciones. HISTORIAL.txt contiene commits reales;
HISTORIAL.bundle conserva el historial Git y se puede clonar con
`git clone HISTORIAL.bundle miga-historial`.
Se excluyen contraseñas, bases locales, sesiones, logs y la carpeta .git activa.
Los documentos de octubre se conservan como antecedentes y este archivo describe
el estado vigente. La arquitectura sigue siendo PHP, JavaScript y SQLite.
