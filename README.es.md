<p align="right"><a href="README.md" lang="en">English</a> · <strong>Español</strong></p>

<h1 align="center"><img src="apps/mobile/android/app/src/main/res/mipmap-xxxhdpi/ic_launcher_round.png" width="104" height="104" alt=""><br>El Encanto Campestre</h1>
<p align="center"><strong>Carta y reservas para Android · Timbío, Cauca, Colombia</strong><br>
Etapa inicial de desarrollo con Scrum · Pruebas funcionales y validación de requisitos</p>
<p align="center">
  <a href="#una-reserva-para-dos">Ver una reserva</a> ·
  <a href="#cómo-validamos-los-requisitos">Pruebas</a> ·
  <a href="#cómo-funciona">Arquitectura</a> ·
  <a href="docs/recorrido/instalacion.md">Instalación local</a>
</p>

**Si el domingo hay pesca, ¿también podemos quedarnos a almorzar?** En El Encanto Campestre los horarios de las actividades y del restaurante pueden ser distintos. Estamos desarrollando esta aplicación para que los visitantes consulten los servicios de cada día, elijan qué quieren comer y soliciten una mesa antes de salir de casa.

<p align="center">
  <a href="docs/recorrido/android/menu.png"><img src="docs/recorrido/android/menu.png" width="30%" alt="Carta Campestre para el próximo día de atención, con el precio y la disponibilidad del sancocho de gallina criolla."></a>
  <a href="docs/recorrido/android/order.png"><img src="docs/recorrido/android/order.png" width="30%" alt="Mi Pedido permite cambiar la cantidad de tilapia ahumada, quitar el plato o reservar solo la mesa."></a>
  <a href="docs/recorrido/android/date.png"><img src="docs/recorrido/android/date.png" width="30%" alt="El calendario muestra los servicios del domingo y permite consultar horarios para dos personas."></a>
</p>

*Carta por fecha, pedido anticipado y calendario de atención. Son tres pruebas distintas en un Galaxy S21. Puedes abrir cada captura para verla en detalle.*

Si la cocina está cerrada el día elegido, el calendario permite consultar las demás actividades y desactiva la búsqueda de mesas. Cuando hay servicio de restaurante, dos personas pueden reservar solo la mesa y elegir los platos al llegar. Para grupos de ocho personas o más, el sistema pide incluir al menos un plato en la solicitud.

<details>
<summary><strong>Qué se puede consultar sin iniciar sesión o sin conexión</strong></summary>

Como visitante puedes leer la carta y las noticias sin iniciar sesión. Para gestionar una reserva necesitas identificarte con Google. En una prueba en Android cerramos sesión, volvimos a entrar con la misma cuenta y recuperamos el borrador en el último paso, con la fecha, las dos personas y la imagen de prueba que habíamos adjuntado.

<p align="center">
  <a href="docs/recorrido/android/news.png"><img src="docs/recorrido/android/news.png" width="30%" alt="Noticias del restaurante disponibles para una persona invitada."></a>
  <a href="docs/recorrido/android/draft.png"><img src="docs/recorrido/android/draft.png" width="30%" alt="Borrador recuperado en el paso cuatro, con la fecha, dos personas y una imagen ficticia."></a>
</p>

Si se pierde la conexión, la aplicación muestra la última carta guardada para esa sede o la que viene incluida con la instalación. Para confirmar precios y disponibilidad hay que volver a conectarse.

[Prueba de acceso como invitado](docs/evidencias/ec75-invitado-xiaomi-2026-11-26/README.md) · [Recuperación del borrador](docs/evidencias/sesion-google-xiaomi-2026-11-26/README.md) · [Carta sin conexión](docs/evidencias/entrega-2026-11-27-android/carta-sin-red-s20-fe.png)

</details>

## Una reserva para dos

**¿Qué pasa si la solicitud llega al restaurante pero falla la carga del comprobante?** Probamos ese caso con una reserva para dos personas en un Galaxy S20 FE. El primer archivo medía 6280 píxeles de ancho y superaba el [límite de 6200](apps/api/src/reservations/reservation-receipt.ts). Cuando el servidor lo rechazó, la solicitud ya tenía un código.

<p align="center">
  <a href="docs/recorrido/android/retry.png"><img src="docs/recorrido/android/retry.png" width="30%" alt="La solicitud tiene código y la aplicación pide otro archivo porque rechazó la primera imagen."></a>
  <a href="docs/recorrido/android/review.png"><img src="docs/recorrido/android/review.png" width="30%" alt="El administrador abre el comprobante de prueba, marcado como ficticio y sin valor."></a>
  <a href="docs/recorrido/android/confirmed.png"><img src="docs/recorrido/android/confirmed.png" width="30%" alt="Mis reservas muestra la solicitud para dos personas con el código original y el estado Confirmada."></a>
</p>

*El aviso al comensal, el comprobante ficticio que abrió el administrador y la reserva confirmada. El código de la primera pantalla coincide con el de la última.*

Volvimos a enviar solo la imagen. El administrador abrió el nuevo archivo, revisó el comprobante y aprobó la solicitud. Al volver a **Mis reservas** con la cuenta del comensal, encontramos la confirmación. En una [prueba de integración con PostgreSQL](apps/api/test/reservations.postgres.spec.ts) verificamos que el reintento dejó una sola reserva en la base de datos.

El pago se realiza por fuera de la aplicación y el personal revisa el comprobante. Para estas pruebas usamos datos ficticios. La aplicación sigue en pruebas internas y aún no está en producción.

## Cómo validamos los requisitos

Trabajamos con Scrum. En cada sprint tomamos historias de usuario, acordamos qué debe ocurrir en cada caso y contrastamos el resultado con los criterios de aceptación. Una prueba del comprobante nos permitió detectar que, después de cargar una imagen válida, todavía aparecía la advertencia anterior. Reprodujimos el fallo en una [prueba del formulario](apps/mobile/src/screens/__tests__/ReservationCreateScreen.test.tsx) y corregimos el mensaje.

| Caso | Qué comprobamos | Qué queda por validar |
| --- | --- | --- |
| Carta y disponibilidad | El calendario distingue los días de restaurante de los días con otras actividades. | Medir la fluidez de una carta de 100 platos con fotos y red móvil. |
| Comprobante | Pudimos reemplazar la imagen sin repetir la solicitud. La prueba automatizada cubre la corrección del aviso. | Repetir el recorrido en un teléfono con la compilación corregida. |
| Confirmación | El comensal vio el cambio de estado en **Mis reservas**. | Comprobar la recepción de la notificación de aprobación o rechazo. |

El 18 de diciembre de 2026 volvimos a ejecutar las [pruebas móviles](docs/recorrido/instalacion.md#ejecutar-las-pruebas-móviles) sobre la versión `6f58de7` de `dev`. Las 151 pruebas automatizadas pasaron. La [entrega del 27 de noviembre de 2026](docs/Entrega_2026-11-27.md) reúne los criterios, las pruebas en Android y los resultados de la API con PostgreSQL. El [plan de sprints](docs/Plan_de_Sprints.md) permite seguir cómo cambió el alcance.

## Cómo funciona

La aplicación en **React Native** separa la creación de la solicitud de la carga del comprobante. La **API en NestJS** comprueba el horario, el cupo y los permisos. Con **Prisma** guardamos en **PostgreSQL** la reserva y la imagen correspondiente.

<picture>
  <source media="(max-width: 640px)" srcset="docs/recorrido/reserva/flow.es.narrow.svg">
  <img src="docs/recorrido/reserva/flow.es.svg" width="100%" alt="La solicitud recibe un código. El comensal adjunta la imagen a esa solicitud y el administrador aprueba la reserva tras revisar el comprobante vigente.">
</picture>

Si el cliente reemplaza la imagen mientras el administrador la revisa, el servidor detecta que cambió el identificador del comprobante. Antes de aprobar la reserva, el administrador debe abrir la nueva versión. Esta verificación se puede seguir en el [cliente móvil](apps/mobile/src/services/reservations.service.ts), el [servicio de reservas](apps/api/src/reservations/reservations.service.ts) y el [modelo de datos](apps/api/prisma/schema.prisma).

## Trabajar con el proyecto

La [guía de instalación](docs/recorrido/instalacion.md) explica cómo preparar el proyecto, ejecutar las pruebas móviles y conectar Android a la API local con Docker. La aplicación y la API comparten [reglas de validación](packages/shared/). El [sitio en Next.js](apps/web/) contiene las páginas para compartir platos y noticias.

[Requisitos](docs/Requisitos_del_Sistema.md) · [Diseño de la interfaz](design/README.md) · [Flujo de trabajo del equipo](docs/Flujo_Equipo_Dev.md) · [Guías técnicas](docs/recorrido/instalacion.md#documentación-del-equipo)

## Equipo

Trabajamos en esta aplicación como parte de la asignatura Electiva V. Yeison también atiende mesas en El Encanto Campestre y conoce de primera mano las preguntas que hacen los visitantes al organizar su salida.

- **Yeison Muñoz** lideró el desarrollo móvil, organizó el repositorio e implementó la consulta de la carta por fecha, la gestión de sesiones y el control que exige revisar la última imagen antes de aprobar una reserva.
- **Alex Santacruz** trabajó en la autenticación y la API, distinguió los errores de consulta de la falta de conexión y comprobó la recuperación de la sesión y del borrador en Android.
- **Fabián Hoyos** trabajó en el modelo de datos, la disponibilidad de platos por fecha y las pruebas de integración con PostgreSQL. También documentó la reserva desde las cuentas del comensal y del administrador.

<sub>Las capturas provienen de las pruebas del equipo entre octubre y noviembre de 2026. Los marcos de Android se añadieron con DeviceStudio para facilitar la lectura.</sub>
