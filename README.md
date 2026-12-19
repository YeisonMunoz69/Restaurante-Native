<p align="right"><strong>English</strong> · <a href="README.es.md" lang="es">Español</a></p>

<h1 align="center"><img src="apps/mobile/android/app/src/main/res/mipmap-xxxhdpi/ic_launcher_round.png" width="104" height="104" alt=""><br>El Encanto Campestre</h1>
<p align="center"><strong>Android menu and table reservations · Timbío, Cauca, Colombia</strong><br>
Early development with Scrum · Functional testing and requirements validation</p>
<p align="center">
  <a href="#a-table-for-two">Follow a booking</a> ·
  <a href="#how-we-check-requirements">Testing</a> ·
  <a href="#how-it-works">Architecture</a> ·
  <a href="docs/recorrido/setup.md">Local setup</a>
</p>

**If we go fishing on Sunday, can we stay for lunch?** At El Encanto Campestre, fishing hours and restaurant hours can differ. We’re building an Android app that lets visitors check what’s open on a given day, choose their food and request a table before leaving home.

<p align="center">
  <a href="docs/recorrido/android/menu.png"><img src="docs/recorrido/android/menu.png" width="30%" alt="The menu shows the price and availability of sancocho for the next opening day."></a>
  <a href="docs/recorrido/android/order.png"><img src="docs/recorrido/android/order.png" width="30%" alt="The guest can change the quantity of smoked tilapia, remove it or reserve a table without ordering."></a>
  <a href="docs/recorrido/android/date.png"><img src="docs/recorrido/android/date.png" width="30%" alt="A Sunday on the calendar lists the available services and offers a time search for two guests."></a>
</p>

*The menu for a specific date, a pre-order and the opening calendar. These are three separate tests on a Galaxy S21. Select any screenshot to enlarge it.*

When the restaurant is closed, the calendar still lists other activities and disables the table search. On a day when the restaurant is open, a couple can book a table and order when they arrive. Parties of eight or more need to include at least one dish in their request.

<details>
<summary><strong>What visitors can do while signed out or offline</strong></summary>

Visitors can browse the menu and read updates without signing in. To manage a booking, they sign in with Google. In an Android test, we signed out, signed back in with the same account and reopened a draft at the final step. The date, party size and sample receipt were still there.

<p align="center">
  <a href="docs/recorrido/android/news.png"><img src="docs/recorrido/android/news.png" width="30%" alt="A visitor can read restaurant news while signed out."></a>
  <a href="docs/recorrido/android/draft.png"><img src="docs/recorrido/android/draft.png" width="30%" alt="The restored draft opens at step four with the date, a party of two and the sample receipt."></a>
</p>

When the connection drops, the app displays the last menu saved for that location or the copy bundled with the app. Guests need to reconnect to confirm prices and availability.

[Guest access test](docs/evidencias/ec75-invitado-xiaomi-2026-11-26/README.md) · [Restoring a draft](docs/evidencias/sesion-google-xiaomi-2026-11-26/README.md) · [Offline menu](docs/evidencias/entrega-2026-11-27-android/carta-sin-red-s20-fe.png)

</details>

## A table for two

**What happens if the restaurant gets the request but the receipt fails to upload?** We tested this on a Galaxy S20 FE with a booking for two. The first image was 6,280 pixels wide, above the [6,200-pixel limit](apps/api/src/reservations/reservation-receipt.ts). By the time the server rejected it, the request already had a booking code.

<p align="center">
  <a href="docs/recorrido/android/retry.png"><img src="docs/recorrido/android/retry.png" width="30%" alt="The request already has a booking code. The app asks for a new image after rejecting the first one."></a>
  <a href="docs/recorrido/android/review.png"><img src="docs/recorrido/android/review.png" width="30%" alt="The manager opens a test receipt marked as fictitious and of no monetary value."></a>
  <a href="docs/recorrido/android/confirmed.png"><img src="docs/recorrido/android/confirmed.png" width="30%" alt="My bookings shows a confirmed table for two under the original code."></a>
</p>

*The message the guest saw, the sample receipt the manager opened and the confirmed booking. The first and last screens show the same code.*

We sent just the replacement image. The manager opened it, reviewed the receipt and approved the request. When we signed back in as the guest, we found the confirmation under **Mis reservas** (My bookings). In a separate [PostgreSQL integration test](apps/api/test/reservations.postgres.spec.ts), we verified that the retry left just one booking in the database.

Guests pay outside the app and staff review the receipt. We used fictitious payment details for these tests. The app is still in internal testing and has not been released to production.

## How we check requirements

We use Scrum. For each sprint, we select user stories, agree on the expected behavior and check the results against the acceptance criteria. In one test, an error message stayed on screen after the guest uploaded a valid replacement. We reproduced the issue in a [form test](apps/mobile/src/screens/__tests__/ReservationCreateScreen.test.tsx) and fixed the message.

| Scenario | What we verified | What still needs testing |
| --- | --- | --- |
| Menu and availability | The calendar distinguishes restaurant days from days with other activities only. | Measure scrolling performance with 100 dishes and photos over a mobile connection. |
| Payment receipt | Guests could replace the image without submitting the request again. An automated test covers the message fix. | Repeat the flow on a phone running the updated build. |
| Confirmation | The guest saw the new status in **Mis reservas**. | Verify that the phone receives an approval or rejection notification. |

On December 18, 2026, we ran the [mobile test suite](docs/recorrido/setup.md#run-the-mobile-tests) again on `dev` at `6f58de7`. All 151 tests passed. The [November 27, 2026 test report](docs/Entrega_2026-11-27.md) records the acceptance criteria, Android tests and API results with PostgreSQL. The [sprint plan](docs/Plan_de_Sprints.md) tracks changes in scope. Both documents are in Spanish.

## How it works

The **React Native** app sends the request and uploads the receipt in separate steps. The **NestJS API** checks opening hours, capacity and permissions. We use **Prisma** to store the booking and its associated image in **PostgreSQL**.

<picture>
  <source media="(max-width: 640px)" srcset="docs/recorrido/reserva/flow.en.narrow.svg">
  <img src="docs/recorrido/reserva/flow.en.svg" width="100%" alt="The request gets a code. The guest attaches a receipt to that request and the manager approves the booking after reviewing the current image.">
</picture>

If the guest replaces the image while the manager is reviewing it, the server detects the change in receipt ID. The manager must open the new version before approving the booking. You can follow this check through the [mobile client](apps/mobile/src/services/reservations.service.ts), [booking service](apps/api/src/reservations/reservations.service.ts) and [data model](apps/api/prisma/schema.prisma).

## Working with the project

The [setup guide](docs/recorrido/setup.md) covers project setup, mobile tests and connecting Android to the local API with Docker. The app and API share [validation rules](packages/shared/). The [Next.js site](apps/web/) provides shareable pages for individual dishes and news posts.

[Requirements](docs/Requisitos_del_Sistema.md) · [Interface design](design/README.md) · [Team workflow](docs/Flujo_Equipo_Dev.md) · [Technical guides](docs/recorrido/setup.md#team-documentation)

## Team

We’re developing this project for El Encanto Campestre as part of the Electiva V course. Yeison’s work serving guests at the restaurant gives the team firsthand experience of the questions people ask when planning a visit.

- **Yeison Muñoz** led mobile development, organized the repository and implemented date-specific menus, session management and the check that ties approval to the current receipt.
- **Alex Santacruz** worked on authentication and the API, distinguished menu request failures from connectivity issues and verified session and draft recovery on Android.
- **Fabián Hoyos** worked on the data model, dish availability by date and PostgreSQL integration tests. He also documented the booking flow from both the guest and manager accounts.

<sub>The screenshots come from team tests in October and November 2026. We added Android frames with DeviceStudio for presentation.</sub>
