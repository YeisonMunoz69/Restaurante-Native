[Volver al README](../../README.es.md) · [English](setup.md)

# El Encanto Campestre en local

Trabajamos desde la rama `dev`. Los comandos parten de la raíz del repositorio en PowerShell. Puedes comprobar la lógica de la aplicación sin tener un teléfono, abrir Docker ni iniciar sesión en el restaurante.

## Ejecutar las pruebas móviles

Usamos Git, npm y Node.js 22.22.3 o una versión posterior de la serie 22. El repositorio agrupa los proyectos con npm workspaces. Compilamos primero el [paquete compartido](../../packages/shared/) para que la aplicación encuentre los tipos y las reglas de validación.

```powershell
npm ci
npm run build --workspace=@encanto/shared
npm run test --workspace=@encanto/mobile
npm run check:i18n --workspace=@encanto/mobile
npx tsc --noEmit --project apps/mobile/tsconfig.json
```

Jest ejecuta pruebas de componentes y lógica, entre ellas el [reintento del comprobante](../../apps/mobile/src/screens/__tests__/ReservationCreateScreen.test.tsx). Los dos últimos comandos revisan los textos de la interfaz y los tipos de TypeScript. La comprobación de la cámara, la conexión o la recepción de notificaciones requiere pruebas adicionales en el dispositivo.

## Preparar la API de desarrollo

El [archivo de Compose](../../apps/api/docker-compose.yml) inicia la API de NestJS. PostgreSQL se prepara por separado. Para hacer pruebas usa una base de datos desechable con permisos para aplicar migraciones. El equipo utilizó PostgreSQL 16. Si la base está en el equipo donde corre Docker Desktop, el contenedor puede usar `host.docker.internal` para llegar a ella.

Crea la configuración local solo si todavía no existe.

```powershell
if (-not (Test-Path -LiteralPath apps/api/.env)) {
    Copy-Item -LiteralPath .env.example -Destination apps/api/.env
}
```

Edita `apps/api/.env` antes de iniciar el servicio. Usa `DATABASE_URL` y `DIRECT_URL` de la misma base de prueba, secretos independientes para `JWT_ACCESS_SECRET` y `JWT_REFRESH_SECRET`, sus tiempos de expiración y `PORT=3000`. Deja `CORS_ORIGIN` vacío si solo pruebas Android. Para una aplicación web indica orígenes explícitos. Mantén las credenciales fuera de Git.

Comprueba que las dos conexiones y cualquier valor previo de `API_RUNTIME_ENV_FILE` apuntan al entorno de prueba. El segundo comando aplica las migraciones a esa base. Espera a que la API termine de iniciar antes de consultar su estado.

```powershell
docker compose -f apps/api/docker-compose.yml build api
docker compose -f apps/api/docker-compose.yml run --rm api npx prisma migrate deploy --schema=apps/api/prisma/schema.prisma
docker compose -f apps/api/docker-compose.yml up -d api
docker compose -f apps/api/docker-compose.yml ps
Invoke-RestMethod http://localhost:3000/api/v1/health
```

La consulta de salud comprueba también la conexión con PostgreSQL. La documentación interactiva, cuando está habilitada, queda en `http://localhost:3000/api/docs`. Una base recién migrada necesita una sede, platos y horarios de ensayo para probar una reserva. Antes de cargar datos revisa las [condiciones del entorno de pruebas](../Pagos_Dinamicos_y_QA_2026-10-22.md). Usa únicamente cuentas e imágenes ficticias.

Si prefieres ejecutar la API con Node en lugar del contenedor, genera el cliente con `npx prisma generate --schema=apps/api/prisma/schema.prisma` y ejecuta `npm run start:dev --workspace=api` con las conexiones accesibles desde el equipo. Elige un solo proceso para el puerto 3000.

## Conectar Android

Para la [compilación de Android](../../apps/mobile/android/build.gradle) usamos JDK 17, SDK 37, Build Tools 37.0.0, NDK 27.1.12297006 y las herramientas de plataforma de Android. Conecta un teléfono de prueba con depuración USB o inicia un emulador. Para probar el acceso con Google, revisa antes la [configuración de las credenciales de prueba](../Google_Login_Preparacion.md). La API usa `GOOGLE_WEB_CLIENT_ID` y la compilación usa `ENCANTO_GOOGLE_WEB_CLIENT_ID`.

Inicia Metro, el servidor de desarrollo de React Native, en una terminal.

```powershell
npm run start --workspace=@encanto/mobile
```

Abre una segunda terminal en la misma carpeta. Con un único dispositivo de prueba disponible, conecta los puertos de Metro y de la API e instala la variante local.

```powershell
adb devices
adb reverse tcp:8081 tcp:8081
adb reverse tcp:3000 tcp:3000
npm run android --workspace=@encanto/mobile
```

La [variante local](../../apps/mobile/android/app/build.gradle) usa el identificador `co.encantocampestre.app.local` y conecta con `http://localhost:3000/api/v1` mediante los túneles. La [configuración de conexión](../../apps/mobile/src/config/connection.ts) distingue esa instalación de la variante que apunta al servidor compartido de desarrollo. Para ensayar cambios con datos ficticios usa la local.

Cuando termines, detén Metro con Ctrl+C y cierra únicamente los servicios de Compose que iniciaste para esta prueba.

```powershell
docker compose -f apps/api/docker-compose.yml down
```

## Documentación del equipo

- [Variables y archivos de entorno](../Variables_de_Entorno.md) y [preparación de Android con Google](../Google_Login_Preparacion.md).
- [Calendario de atención](../Calendario_Atencion.md), [disponibilidad de platos](../Disponibilidad_Platos_EC28.md) y [reservas](../Reservas_EC31_EC40.md).
- [Prueba local con Docker y Android](../evidencias/pedido-calendario-s21-2026-10-22/README.md), [comprobaciones en el Galaxy S21](../evidencias/continuidad-s21-2026-10-26/README.md) y [entrega de noviembre](../Entrega_2026-11-27.md).
- [Lista de historias](../Backlog_Jira.md), [tareas del equipo](../Encargos_Equipo.md), [seguimiento de octubre](../Continuidad_Alex_2026-10-26.md) y [decisiones pendientes](../Decisiones_Pendientes_y_Riesgos.md).
- [Reglas del proyecto](../../Reglas.md), [integración y despliegue de desarrollo](../Resumen_CI_CD_Dev.md) y [guía del servidor de pruebas](../Despliegue_VPS_Staging.md).
- [Código del diagrama de reserva](reserva/generar.py). El generador comprueba las rutas de la aplicación y la API antes de crear los SVG en ambos idiomas.
