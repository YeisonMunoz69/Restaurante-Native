[Back to the README](../../README.md) · [Español](instalacion.md)

# Running El Encanto Campestre locally

We work from the `dev` branch. Run the commands below in PowerShell from the repository root. You can test the mobile logic without a phone, Docker or a restaurant account.

## Run the mobile tests

We use Git, npm and Node.js 22.22.3 or a later 22.x release. The repository uses npm workspaces. We build the [shared package](../../packages/shared/) first so the app can use its types and validation rules.

```powershell
npm ci
npm run build --workspace=@encanto/shared
npm run test --workspace=@encanto/mobile
npm run check:i18n --workspace=@encanto/mobile
npx tsc --noEmit --project apps/mobile/tsconfig.json
```

Jest checks components and application logic, including [retrying a receipt upload](../../apps/mobile/src/screens/__tests__/ReservationCreateScreen.test.tsx). The last two commands check interface strings and TypeScript types. Camera access, connectivity and notification delivery need separate device testing.

## Set up the development API

The [Compose file](../../apps/api/docker-compose.yml) starts the NestJS API. Provision PostgreSQL separately. Use a disposable database with permissions for migrations. Our integration tests used PostgreSQL 16. If PostgreSQL runs on the Docker Desktop host, the container can reach it at `host.docker.internal`.

Create the local configuration file only if it does not exist yet.

```powershell
if (-not (Test-Path -LiteralPath apps/api/.env)) {
    Copy-Item -LiteralPath .env.example -Destination apps/api/.env
}
```

Edit `apps/api/.env` before starting the service. Set `DATABASE_URL` and `DIRECT_URL` for the same test database. Set separate values for `JWT_ACCESS_SECRET` and `JWT_REFRESH_SECRET`, their expiration times and `PORT=3000`. Leave `CORS_ORIGIN` empty for Android alone. For a web client, list the allowed origins explicitly. Keep credentials out of Git.

Check both database connections and any existing `API_RUNTIME_ENV_FILE` override. The second command applies migrations to the selected database. Wait for the API to finish starting before checking its health.

```powershell
docker compose -f apps/api/docker-compose.yml build api
docker compose -f apps/api/docker-compose.yml run --rm api npx prisma migrate deploy --schema=apps/api/prisma/schema.prisma
docker compose -f apps/api/docker-compose.yml up -d api
docker compose -f apps/api/docker-compose.yml ps
Invoke-RestMethod http://localhost:3000/api/v1/health
```

The health check also tests PostgreSQL connectivity. Interactive documentation, when enabled, runs at `http://localhost:3000/api/docs`. A newly migrated database needs a test location, dishes and opening hours before you can book a table. Review the [test environment notes](../Pagos_Dinamicos_y_QA_2026-10-22.md) before loading data. Use fictitious accounts and receipts.

To run the API directly with Node, generate the client with `npx prisma generate --schema=apps/api/prisma/schema.prisma` and run `npm run start:dev --workspace=api` with connections reachable from the host. Only one process should use port 3000.

## Connect Android

The [Android build](../../apps/mobile/android/build.gradle) uses JDK 17, SDK 37, Build Tools 37.0.0, NDK 27.1.12297006 and Android platform tools. Connect a test phone with USB debugging enabled or start an emulator. To test Google sign-in, review the [Google test configuration](../Google_Login_Preparacion.md) first. The API uses `GOOGLE_WEB_CLIENT_ID` and the Android build uses `ENCANTO_GOOGLE_WEB_CLIENT_ID`.

Start Metro, the React Native development server, in one terminal.

```powershell
npm run start --workspace=@encanto/mobile
```

Open a second terminal in the same directory. With one test device connected, forward the Metro and API ports and install the local build.

```powershell
adb devices
adb reverse tcp:8081 tcp:8081
adb reverse tcp:3000 tcp:3000
npm run android --workspace=@encanto/mobile
```

The [local build](../../apps/mobile/android/app/build.gradle) uses the package ID `co.encantocampestre.app.local` and connects to `http://localhost:3000/api/v1` through the forwarded ports. The [connection settings](../../apps/mobile/src/config/connection.ts) distinguish it from the build that connects to the shared development server. Use the local build for experiments with sample data.

When finished, stop Metro with Ctrl+C and shut down only the Compose services you started for this test.

```powershell
docker compose -f apps/api/docker-compose.yml down
```

## Team documentation

The team keeps the following project records in Spanish.

- [Environment files](../Variables_de_Entorno.md) and [Google sign-in for Android](../Google_Login_Preparacion.md).
- [Opening calendar](../Calendario_Atencion.md), [dish availability](../Disponibilidad_Platos_EC28.md) and [reservations](../Reservas_EC31_EC40.md).
- [Local Docker and Android test](../evidencias/pedido-calendario-s21-2026-10-22/README.md), [Galaxy S21 checks](../evidencias/continuidad-s21-2026-10-26/README.md) and [November test report](../Entrega_2026-11-27.md).
- [User stories](../Backlog_Jira.md), [team assignments](../Encargos_Equipo.md), [October handoff](../Continuidad_Alex_2026-10-26.md) and [open decisions](../Decisiones_Pendientes_y_Riesgos.md).
- [Project rules](../../Reglas.md), [development pipeline](../Resumen_CI_CD_Dev.md) and [test server guide](../Despliegue_VPS_Staging.md).
- [Booking diagram source](reserva/generar.py). The generator checks the app and API routes before producing the SVGs in both languages.
