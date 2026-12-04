# Contracts: выпуск и подключение к миграции Elwark

3 декабря 2026 года (обновлено 4 декабря). [Общий порядок](../../ELWARK-MIGRATION.md) (§2.4, §4.1, M01) — источник решений; при противоречии действует он. Документ дополняет [README](../README.md), [общий документ взаимодействия](RPC.md), [сверку границ](USER-DATA-CONTRACT-GAPS.md) и [distribution spec](../../Elwark.Identity/docs/superpowers/specs/2026-11-29-protobuf-contracts-distribution.md).

Нумерация шагов только K0–K3. Прежние C1–C5 distribution spec сведены в K так: C1 (schemas, mapping) — K0 и K1.1; C2 (проверка схем) — K1.2–K1.3; C3 (release, submodule) — K1.5 и K2; C4 (listeners и adapters) — задачи реализации владельцев (I3–I7, F, B, H) и их проверки; C5 (mixed-version) — K3 и M10 перед M11.

## Текущее состояние (3 декабря 2026)

- 27 proto / 94 RPC черновика были закоммичены и запушены (HEAD `5be1453`). K1.1 внесён в схемы: 21 proto / 62 RPC; `docs/RPC.md` переписан вручную по текущим proto. Не выполнено только запуски Buf (`format`, `lint`, `build`, `breaking`): их делает владелец на другой машине. Каталога `proto/elwark/notification` нет; Notification runtime удалён, история сохранена в Git.
- `VERSION` = `1.0.0`, тегов нет, опубликованного baseline нет.
- Proto Billing нет (K1.4). Правки §4.1 общего файла (кроме Billing) внесены в схемы K1.1; semantic notes — в `CHANGELOG.md`.
- Решение владельца 2026-12-04: репозиторий содержит только контракты (`proto/`), общий документ взаимодействия (`docs/RPC.md`) и минимальную проверку схем (`buf.yaml`, один job CI). Тесты, fixtures, smoke, `tools/`, `toolchain.lock.json` и `examples/` удалены; взаимодействие проверяется позже на тестовых стендах потребителей.
- Нет: `compatibility/consumers.yaml`, release descriptor/source archive/checksum manifest, валидации «tag = `VERSION`» (проверяется вручную владельцем).
- Проверки в репозитории: `.github/workflows/contracts.yml` — `buf format --diff --exit-code`, `buf lint`, `buf breaking` против последнего тега `v*` (пока тега нет, пропускается).

## K0. Инвентарь и семантика (M00)

Только документы и таблицы; `.proto` не меняются.

- [ ] Полное покрытие RPC: действия Folio `admin/` (реестр parity Folio), функции ControlPanel (реестр Backoffice), Identity account/contact/roles, операции Fit. Не переносить arbitrary JSON и raw provider DTO.
- [ ] Для каждого поля зафиксировать ограничения, enum/oneof/optional defaults и список безопасных полей. Адреса доставки видны только в Identity ContactAdmin и отсутствуют в ответах продуктов.
- [ ] Сопоставить Folio grant-change notification с готовым content и outbox (без business message type).
- [ ] Зафиксировать границы из общего файла: вход только Google/Microsoft, passkey — дополнительная защита, восстановление через provider + TOTP (6 цифр, шаг 30 с, допуск ±1 шаг) либо recovery code; контакты только в Identity; Google Health consent/tokens только в Fit; продукты не вызывают друг друга; всё внутреннее — native gRPC/TLS; browser BFF, OIDC, вебхуки и desktop licensing Folio — HTTPS; AccountDeleted — событие без опроса продуктов.

**Выход:** каждый consumer/action старого кода имеет owner и целевой RPC либо явное исключение.

## K1. Первый выпуск (M01)

### K1.1. Правки схем по §4.1 общего файла

**Файлы:** `proto/elwark/**`, `docs/RPC.md` (вручную), `CHANGELOG.md`.

Удалить:

- [x] membership RPC (`GetApplicationMembership`, `MembershipAdminService`) и `application_memberships`;
- [x] `MessagingService.CancelMessage`/`CancelMessageRequest`, `RetryMessageRequest`, `MESSAGE_STATUS_CANCELLED`;
- [x] `ListSessions`/`RevokeSession`/`SessionSummary` (остаются `RevokeAccountSessions` и passkey operations);
- [x] `ListAuditEvents`/`AuditEventSummary`/`identity.audit.read` Identity и `ListAuditEvents`/`fit.audit.read` Fit (audit только в Backoffice.Server);
- [x] `StaffAdminService`/`StaffGrant`/`StaffGrantChanged` (ListGrants, GrantRole, RevokeGrant, GetEffectivePermissions);
- [x] у сообщений `expires_at`, `MessageStatus.expired`, business oneof, `request_hash`/JCS и hash callback (`payloadHash`, `emailType`), `source_message_id`;
- [x] `proto/elwark/folio/admin/v1/commerce_service.proto` (платежи уходят в Billing);
- [x] `proto/elwark/folio/admin/v1/audit_service.proto` (решено: у Folio нет admin audit, журнал только в Backoffice.Server);
- [x] цены и валюты из `elwark.folio.admin.v1.CatalogService` (цены принадлежат Billing);
- [x] `elwark.communication.v1.MessageDeliveryAuthorizationService` с `CheckDelivery` (`message_delivery_authorization_service.proto`) и все callback Identity→продукт.

Добавить или изменить:

- [x] `EnqueueMessage`: `AccountId`, `idempotency_key`, готовый content (email subject/text/optional html), обязательный `scheduled_at` (Timestamp с presence, UTC «не раньше»); first accepted wins по caller/key.
- [x] `GetMessageStatus` возвращает `pending` / `sent` / `not_found`; ручного повтора (`RetryMessageRequest`) нет.
- [x] AccountAdmin: чтение и замена `roles` (string[]); allowlist в `accounts.roles`: `identity.owner`, `identity.admin`, `folio.admin`, `folio.viewer`, `fit.operator`, `fit.viewer`, `billing.admin`, `billing.viewer`; claim ролей в токене.
- [x] `StaffAuthorizationService.GetAccessContext` (только Identity admission/session/UV, без product permissions).
- [x] Формат типа события `<домен>.<событие>.v<N>`, например `elwark.identity.account.deleted.v1`.
- [x] `elwark.folio.admin.v1` под задачу 07 Folio (лицензии, подарки, релизы, feature flags, overview); админ-API Folio сразу gRPC. `product_account_service.proto` сверен на K1.1 с границей Identity и удалён (аккаунты и роли — Identity, лицензии аккаунта — фильтр `ListLicenses`; локальный бан продукта в список задачи 07 не входит).
- [ ] Proto Billing (K1.4).

**Приёмка K1.1:**

- [x] Каждая правка имеет semantic notes в `CHANGELOG.md`: лимиты, permission mapping (audience, scope и роль для каждого RPC), ошибки, deadlines.
- [x] `docs/RPC.md` переписан вручную и совпадает с proto (62 RPC).
- [x] Два независимых ревью; решения сверх документов приняты владельцем 2026-12-04 (CHANGELOG, «Решения владельца»).
- [ ] `buf format --diff --exit-code`, `buf lint`, `buf build` без ошибок (до первого тега `buf breaking` пропускается; после тега — только против тега): владелец запускает на другой машине.

Остальные задачи K1 и задачи Identity I4 и I7 не начинаются до принятия K1.1.

### K1.2. Минимальная проверка схем: buf.yaml и CI format/lint/breaking

- [x] `buf.yaml` (lint STANDARD, breaking FILE); `.github/workflows/contracts.yml` — один job: Buf 1.75.0, `buf format --diff --exit-code`, `buf lint`, `buf breaking` против последнего тега `v*` (пока тега нет, пропускается). Без .NET, Rust и Python; `tests/`, `tools/`, `toolchain.lock.json` и `examples/` удалены.
- [ ] Приёмка: локальный запуск этих трёх команд владельцем проходит.

### K1.3. Реальный запуск CI на GitHub

- [ ] Реальный запуск CI на GitHub: подготовленный workflow не считается успешным запуском. Job зелёный на commit выпуска.

### K1.4. Proto Billing

Из [плана Billing](../../Elwark.Billing/docs/PLAN.md), раздел «Контракты». Входят в выпуск M01 либо в следующий выпуск, но до задачи L1 Billing.

| Файл | Сервис | Реализует | Вызывает |
| --- | --- | --- | --- |
| `proto/elwark/billing/v1/checkout_service.proto` | `elwark.billing.v1.CheckoutService`: `ListOffers`, `CreateCheckout`, `GetCheckout` (позже `CancelSubscription`) | Billing | Folio, Fit |
| `proto/elwark/billing/v1/receipts_service.proto` | `elwark.billing.v1.ReceiptsService`: `ListReceipts`, `GetReceipt` | Billing | Identity («Покупки») |
| `proto/elwark/billing/events/v1/billing_events_service.proto` | `elwark.billing.events.v1.BillingEventsService`: `HandleBillingEvent` (`PurchaseCompleted`, `PurchaseReversed`) | каждый продукт | Billing |
| `proto/elwark/billing/admin/v1/operations_service.proto` | `elwark.billing.admin.v1.OperationsService`: предложения, цены, провайдеры, заказы, ручной возврат | Billing | Backoffice |

- [ ] Общие типы (AccountId, ошибки, MutationContext) берутся из `elwark.common.v1`. Роли `billing.admin`/`billing.viewer` и permission mapping — по K1.1.
- [ ] Приёмка: Buf, запись в `docs/RPC.md` (вручную), review владельца.

### K1.5. Тег и выпуск

- [ ] Review и merge правок K1.1–K1.4 (по указанию владельца); `VERSION` совпадает с тегом (`v1.0.0`, если тег ещё не публиковался; иначе следующая версия); CI на этом commit зелёный.
- [ ] Release descriptor, source archive и checksum manifest не создаются: тег `vX.Y.Z` указывает на commit, владелец сверяет его с `VERSION` вручную.
- [ ] Агент готовит выпуск и **останавливается**: повышение `VERSION`, запись в `CHANGELOG.md` и точные команды публикации (`git tag -a vX.Y.Z -m ...`, `git push origin vX.Y.Z`) передаются владельцу. Тег создаёт и публикует только владелец; он же ограничивает перемещение опубликованных тегов и force push. После публикации агент продолжает с K2 и сохраняет previous release commit для следующего `buf breaking`.

## K2. Подключение потребителей (M01, затем по этапам)

| Consumer | Генерация и граница | Этап gate |
| --- | --- | --- |
| Identity.Api | servers AccountRead, Messaging, StaffAuthorization, Admin; clients Billing | M03 |
| Identity.Worker | clients AccountEvents подписчиков | M04–M05 |
| Backoffice.Server | clients Identity, Folio, Fit, Billing admin | M07 |
| Folio server (.NET 11) | `Grpc.AspNetCore`, `Grpc.Net.Client`, `Grpc.Tools`, servers Folio admin и `HandleBillingEvent`, clients Identity и Billing | M06/M08 |
| Fit backend | clients Identity и Billing, servers Fit admin и `HandleBillingEvent` | M09 |
| Billing | servers Checkout, Receipts, Admin; clients `HandleBillingEvent` | M09B |

- [ ] Для каждого consumer агент готовит содержимое `.gitmodules` и точные команды `git submodule add <url> contracts` с последующим `git -C contracts checkout vX.Y.Z` и `git add .gitmodules contracts` и **останавливается**; команды выполняет владелец. Далее agent настраивает read-only доступ в CI и recursive checkout. Все .NET-проекты — net11.0, SDK 11.0.100, images 11.
- [ ] Код генерируется при сборке из `contracts/proto` (.NET Grpc.Tools) со своими NuGet locks; ручные копии proto удаляются после переключения handlers.
- [ ] Build падает при отсутствующем, грязном или несовпавшем gitlink; `git submodule update --remote` в build запрещён. Обновление pin — отдельный PR.
- [ ] Для прототипа до выпуска тега допустим локальный путь `../Elwark.Contracts`, но задача принимается только на теге.
- [ ] Новый тег владелец сверяет с pin каждого потребителя вручную; автоматического инструмента проверки обновлений в репозитории нет.

**Выход M01:** тег, submodule у существующих потребителей. Для отсутствующих host фиксируется pending integration; реальный сервер проверяется в своём репозитории, сборка не заменяет runtime acceptance.

## K3. Контроль следующих выпусков (M01 и далее)

Правило: изменение схемы → review владельца → release (тег) → PR обновления pin у потребителей.

- [ ] `compatibility/consumers.yaml` (сейчас нет): repository, версия и commit Contracts, поддерживаемые методы, минимальный релиз сервера, ссылка на evidence. Это манифест координации, не service discovery.
- [ ] Каждый PR схем содержит schema diff, semantic changelog и вручную обновлённый `docs/RPC.md`; `buf breaking` FILE против предыдущего release; запрет reuse tags и значений enum.
- [ ] Additive rollout: release схем → сервер → клиент → canary. Несовместимое — новый package major `.v2` с переходным периодом.
- [ ] PR обновления pin проверяет compile, unknown enum/oneof, deadlines/errors и тесты продукта.
- [ ] Тег не перемещается. Mixed-version проверка (новый сервер со старым клиентом; новый клиент раньше сервера получает явный `UNIMPLEMENTED`) — в M10.

**Evidence:** `docs/implementation/releases.md` (создаётся с первым выпуском): commit тега, запуск CI, pins потребителей. Токены и секреты в документацию не записываются.
