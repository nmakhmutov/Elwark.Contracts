# Contracts: выпуск и подключение к миграции Elwark

3 декабря 2026 года. [Общий порядок](../../ELWARK-MIGRATION.md) (§2.4, §4.1, M01) — источник решений; при противоречии действует он. Документ дополняет [README](../README.md), [RPC inventory](RPC.md), [сверку границ](USER-DATA-CONTRACT-GAPS.md) и [distribution spec](../../Elwark.Identity/docs/superpowers/specs/2026-11-29-protobuf-contracts-distribution.md).

Нумерация шагов только K0–K3. Прежние C1–C5 distribution spec сведены в K так: C1 (schemas, mapping) — K0 и K1.1; C2 (toolchain, fixtures) — K1.2–K1.3; C3 (release, submodule) — K1.5 и K2; C4 (listeners и adapters) — задачи реализации владельцев (I3–I7, F, B, H) и их проверки; C5 (mixed-version) — K3 и M10 перед M11.

## Текущее состояние (3 декабря 2026)

- 27 proto / 94 RPC черновика закоммичены и запушены (ветка по умолчанию, HEAD `5be1453`). K1.1 внесён в рабочее дерево без коммита: 21 proto / 62 RPC, fixtures `tests/fixtures` и `tests/test_fixtures.py`, обновлены .NET и Rust smoke (Rust не компилировался); .NET smoke write+verify проходит. Buf не запускался, `docs/RPC.md` не перегенерирован: приёмка K1.1 (format/lint/build/breaking, `generate_catalog.py --check`, `test_fixtures.py` с `BUF`) остаётся. Каталога `proto/elwark/notification` нет; Notification runtime удалён, история сохранена в Git.
- `VERSION` = `1.0.0`, тегов нет, опубликованного baseline нет.
- Proto Billing нет (K1.4). Правки §4.1 общего файла (кроме Billing) внесены в схемы K1.1; semantic notes — в `CHANGELOG.md`.
- `toolchain.lock.json` содержит `dotnetSdk: 10.0.201`, CI (`.github/workflows/contracts.yml`) — `dotnet-version: 10.0.201`, `tests/smoke/dotnet` — net10.0. Прежний успешный smoke не подтверждает net11.0.
- Нет: `compatibility/consumers.yaml`, release descriptor/source archive/checksum manifest (CI только сохраняет `.artifacts/contracts.binpb` как artifact), валидации «tag = `VERSION`».
- Инструменты в репозитории: `tools/verify.py` (format, lint, build, свежесть каталога, breaking против `--against`, `--smoke`), `tools/generate_catalog.py` (`--check`), `tools/check_updates.py`; тесты `tests/test_breaking_gate.py`, `tests/test_updates.py`; smoke `tests/smoke/dotnet` и `tests/smoke/rust` (Rust-smoke удаляется в K1.2: Folio server пишется на .NET 11, решение владельца 2026-12-04).

## K0. Инвентарь и семантика (M00)

Только документы и таблицы; `.proto` не меняются.

- [ ] Полное покрытие RPC: действия Folio `admin/` (реестр parity Folio), функции ControlPanel (реестр Backoffice), Identity account/contact/roles, операции Fit. Не переносить arbitrary JSON и raw provider DTO.
- [ ] Для каждого поля зафиксировать ограничения, enum/oneof/optional defaults и список безопасных полей. Адреса доставки видны только в Identity ContactAdmin и отсутствуют в ответах продуктов.
- [ ] Сопоставить Folio grant-change notification с готовым content и outbox (без business message type).
- [ ] Зафиксировать границы из общего файла: вход только Google/Microsoft, passkey — дополнительная защита, восстановление через provider + TOTP (6 цифр, шаг 30 с, допуск ±1 шаг) либо recovery code; контакты только в Identity; Google Health consent/tokens только в Fit; продукты не вызывают друг друга; всё внутреннее — native gRPC/TLS; browser BFF, OIDC, вебхуки и desktop licensing Folio — HTTPS; AccountDeleted — событие без опроса продуктов.

**Выход:** каждый consumer/action старого кода имеет owner и целевой RPC либо явное исключение.

## K1. Первый выпуск (M01)

### K1.1. Правки схем по §4.1 общего файла

**Файлы:** `proto/elwark/**`, затем `docs/RPC.md` (генерируется), `CHANGELOG.md`, `tests`, fixtures.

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

**Приёмка K1.1:** каждая правка имеет semantic notes в `CHANGELOG.md`, лимиты, permission mapping (какой scope/роль проверяет API), `buf format`, `buf lint`, `buf build`, `buf breaking` (до тега допустим bootstrap, после тега — только против тега), fixtures (positive, negative, presence/UTC, AccountId > 2^53, unknown enum, oneof absence) и свежий `docs/RPC.md` (`python3 tools/generate_catalog.py --check`). Остальные задачи K1 и задачи Identity I4 и I7 не начинаются до принятия K1.1.

### K1.2. Toolchain net11.0

- [ ] `toolchain.lock.json`: `dotnetSdk` 11.0.100; `.github/workflows/contracts.yml`: `dotnet-version` 11.0.x; `tests/smoke/dotnet/Contracts.Smoke.csproj` — net11.0, обновить `packages.lock.json`; Folio server — потребитель .NET 11 (решение владельца 2026-12-04).
- [ ] Удалить Rust-smoke (`tests/smoke/rust`), Rust из `toolchain.lock.json`, `tools/verify.py` и workflow; `--smoke` становится .NET-only roundtrip.
- [ ] Приёмка: `python3 tools/verify.py --buf <путь> --against <base> --smoke` проходит, .NET 11 smoke (бинарный roundtrip) успешен.

### K1.3. Проверки

- [ ] `python3 tools/verify.py --buf <путь> --against <base> --smoke`; `BUF=<путь> python3 -m unittest discover -s tests -p 'test_*.py' -v`. Integration-тест breaking в CI не пропускается.
- [ ] Реальный запуск CI на GitHub: подготовленный workflow не считается успешным запуском.

### K1.4. Proto Billing

Из [плана Billing](../../Elwark.Billing/docs/PLAN.md), раздел «Контракты». Входят в выпуск M01 либо в следующий выпуск, но до задачи L1 Billing.

| Файл | Сервис | Реализует | Вызывает |
| --- | --- | --- | --- |
| `proto/elwark/billing/v1/checkout_service.proto` | `elwark.billing.v1.CheckoutService`: `ListOffers`, `CreateCheckout`, `GetCheckout` (позже `CancelSubscription`) | Billing | Folio, Fit |
| `proto/elwark/billing/v1/receipts_service.proto` | `elwark.billing.v1.ReceiptsService`: `ListReceipts`, `GetReceipt` | Billing | Identity («Покупки») |
| `proto/elwark/billing/events/v1/billing_events_service.proto` | `elwark.billing.events.v1.BillingEventsService`: `HandleBillingEvent` (`PurchaseCompleted`, `PurchaseReversed`) | каждый продукт | Billing |
| `proto/elwark/billing/admin/v1/operations_service.proto` | `elwark.billing.admin.v1.OperationsService`: предложения, цены, провайдеры, заказы, ручной возврат | Billing | Backoffice |

- [ ] Общие типы (AccountId, ошибки, MutationContext) берутся из `elwark.common.v1`. Роли `billing.admin`/`billing.viewer` и permission mapping — по K1.1.
- [ ] Приёмка: Buf, fixtures, запись в `docs/RPC.md`, review владельца.

### K1.5. Тег и выпуск

- [ ] Review и merge правок K1.1–K1.4 (по указанию владельца); `VERSION` совпадает с тегом (`v1.0.0`, если тег ещё не публиковался; иначе следующая версия); CI на этом commit зелёный.
- [ ] Release descriptor, source archive и checksum manifest сейчас не создаются автоматически: создание — часть K1.5 (скрипт или шаг workflow), не выдуманная готовая функция. Валидация «tag = `VERSION`» — там же.
- [ ] Агент готовит выпуск и **останавливается**: повышение `VERSION`, запись в `CHANGELOG.md`, checksum manifest и точные команды публикации (`git tag -a vX.Y.Z -m ...`, `git push origin vX.Y.Z`) передаются владельцу. Тег создаёт и публикует только владелец; он же ограничивает перемещение опубликованных тегов и force push. После публикации агент продолжает с K2 и сохраняет previous release commit для следующего `buf breaking`.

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
- [ ] Dependabot по `examples/consumer-dependabot.yml` и/или `tools/check_updates.py` (exit 2 — есть новый release, это не команда обновить production).

**Выход M01:** тег, .NET 11 smoke, submodule у существующих потребителей. Для отсутствующих host фиксируется pending integration; реальный сервер проверяется в своём репозитории, compile smoke не заменяет runtime acceptance.

## K3. Контроль следующих выпусков (M01 и далее)

Правило: изменение схемы → review владельца → release (тег) → PR обновления pin у потребителей.

- [ ] `compatibility/consumers.yaml` (сейчас нет): repository, версия и commit Contracts, поддерживаемые методы, минимальный релиз сервера, ссылка на evidence. Это манифест координации, не service discovery.
- [ ] Каждый PR схем содержит descriptor/API diff и semantic changelog; `buf breaking` FILE против base revision и против предыдущего release; запрет reuse tags и значений enum.
- [ ] Additive rollout: release схем → сервер → клиент → canary. Несовместимое — новый package major `.v2` с переходным периодом.
- [ ] PR обновления pin проверяет compile, unknown enum/oneof, deadlines/errors и тесты продукта.
- [ ] Тег не перемещается. Mixed-version проверка (новый сервер со старым клиентом; новый клиент раньше сервера получает явный `UNIMPLEMENTED`) — в M10.

**Evidence:** `docs/implementation/releases.md` (создаётся с первым выпуском): commit, checksum descriptor, запуск CI, pins потребителей. Токены и секреты в документацию не записываются.
