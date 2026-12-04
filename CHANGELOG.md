# Changelog

## Не выпущено: K1.1 — правки схем по §4.1 общего файла

Рабочее дерево без коммита: 27 proto / 94 RPC черновика превращены в 21 proto / 62 RPC. `VERSION` не менялся (выпуск — K1.5). Тегов нет, поэтому wire-совместимость с черновиком не требовалась: удалённые поля и RPC убраны без `reserved`, номера полей переупорядочены компактно. `docs/RPC.md` ещё содержит прежние 94 RPC и должен быть перегенерирован (`python3 tools/generate_catalog.py --buf <buf>`); Buf на машине разработки не запускался.

### Удалено

- `proto/elwark/communication/v1/message_delivery_authorization_service.proto` (`CheckDelivery`): Identity продуктам не звонит.
- `proto/elwark/identity/admin/v1/membership_admin_service.proto`, `AccountReadService.GetApplicationMembership`, `MembershipSummary`, `Membership`, фильтр `application_id` в `ListAccountsRequest`.
- `proto/elwark/identity/admin/v1/staff_admin_service.proto` (`StaffAdminService`, `StaffGrant`), `StaffGrantChanged` в `AccountEvent`.
- `SessionAdminService.ListSessions`/`RevokeSession`, `SessionSummary` (остались `RevokeAccountSessions`, `ListPasskeys`, `RevokePasskey`).
- Audit: `IdentityOperationsService.ListAuditEvents`, `AuditEventSummary`, Fit `OperationsService.ListAuditEvents`, `OperationAuditEvent`, Folio `audit_service.proto`. Административный audit ведёт только Backoffice.Server.
- Сообщения: `MessagingService.CancelMessage`, `MessageAdminService.RetryMessageRequest`/`CancelMessageRequest`/`RequestMessageReconciliation`, `MESSAGE_STATUS_CANCELLED`/`EXPIRED`/`DELIVERY_UNKNOWN` и остальные промежуточные статусы, `expires_at`, `source_message_id`, `source_occurred_at`, `channel_code` запроса, business oneof (`FolioLicenseIssuedV1`, `FolioLicenseKeyV1`, `FitSyncAttentionV1`), hash и `message_type` (`error_code`, `revision`, `updated_at` и `message_type` убраны из `MessageRequestSummary`), счётчик `unknown` очереди.
- `StaffAuthorizationService.AuthorizeOperation` (поля `permission`, `operation_hash`, `permissions_revision`, `decision_id`) заменён на `GetAccessContext`.
- Folio: `commerce_service.proto` (заказы, платёжные события, провайдеры, правила маршрутизации), цены и валюты (`ListPrices`/`GetPrice`/`CreatePrice`/`UpdatePrice`/`DeletePrice`, `Price`, `ProviderPriceMapping`, `default_currency`), `ListValidationEvents`, `ListDesktopRegistrations` (`RegistrationSummary`), `registered_build_id`, `machine_label`, `source` лицензии, счётчики заказов и платёжных событий в overview.
- `proto/elwark/folio/admin/v1/product_account_service.proto` целиком: по задаче 07 аккаунты и роли — Identity, лицензии аккаунта — фильтр `ListLicenses`, Folio не отдаёт имена и контакты; локальный аккаунт Folio хранит только `id` (= AccountId Identity), `created_at`, `disabled_at`. Лицензии аккаунта читает `ListLicenses` с `account_id`. RPC локального бана (`SetProductAccess`) в список задачи 07 не входит и не добавлен (вопрос владельцу).

### Добавлено и изменено

- `MessagingService.EnqueueMessage`: `account_id`, `idempotency_key`, `scheduled_at` (Timestamp с presence, обязателен), `oneof content { EmailContent email }` (`subject`, `text`, `optional html`). `MessagingService.GetMessageStatus` возвращает `MessageStatus` `PENDING` / `SENT` / `NOT_FOUND` и `processed_at` (только для `SENT`). `EnqueueMessageResponse`: `message_id`, `status`, `accepted_at`, `replayed`.
- `AccountAdminService.GetAccountRoles` и `ReplaceAccountRoles` (`AccountRoles`: `account_id`, `repeated string roles`, `revision`).
- `StaffAuthorizationService.GetAccessContext`: только допуск Identity, сессия и UV; без product permissions и ролей.
- `elwark.folio.admin.v1` под задачу 07: `LicenseKind` (`PAID`, `GIFT`), `issued_by`, `LicenseService.ListLicenseDevices` (устройства лицензии с последней версией, сборкой, каналом, ОС и архитектурой), `PreviewFeatureAccess` по `version` и `channel`, `FeatureFlag.channels`, `Product` без валюты (`default_seats`), `OverviewService.GetOverview` с `VersionStat` и окном `from`/`to`, `ReleaseDetails` без регистраций.
- `MessageAdminService` и `IdentityOperationsService` оставлены только для чтения очереди, воркеров и клиентов; `MessageRequestSummary` получил `scheduled_at`, `processed_at` и `MessageStatus`.
- Fixtures `tests/fixtures/**` и `tests/test_fixtures.py`; `tests/test_breaking_gate.py` мутирует поле `idempotency_key` вместо удалённого `source_message_id`; .NET smoke переведён на новый `EnqueueMessageRequest`, Rust smoke обновлён по тому же образцу (не компилировался на этой машине; удаляется в K1.2).

### Semantic notes: сообщения

- Порядок проверок `EnqueueMessage`: machine-аутентификация и scope, поиск записи по (caller, `idempotency_key`), и только затем валидация нового запроса. Известный ключ возвращает первый результат (`replayed = true`) без сравнения тела, `account_id`, content и `scheduled_at`; первый принятый запрос побеждает. Другой caller чужой результат не получает. После удаления записи ключ можно использовать заново; lost ACK и crash могут дать дубль письма.
- `scheduled_at`: абсолютное UTC-время «не раньше»; значение `<=` серверного now означает отправку сразу, будущее ждёт в общей очереди. Отсутствие поля для нового ключа — `INVALID_ARGUMENT` (нарушение `scheduled_at`), серверного значения по умолчанию нет. Тихих часов нет: продукт сам выбирает время.
- Content: отсутствие `content` (oneof не установлен) для нового ключа — `INVALID_ARGUMENT`. Адрес, провайдера и отправителя выбирает Identity; запрос их не содержит.
- Предлагаемые лимиты (владельцу на утверждение): `idempotency_key` 1–128 символов из `[A-Za-z0-9._:/-]`; `subject` 1–255 символов без переводов строки; `text` 1–100000 символов; `html` до 200000 символов (если задан, непустой); тело запроса до 512 КиБ; `scheduled_at` не дальше 365 суток от серверного now. Нарушение — `INVALID_ARGUMENT` с `ErrorDetail.violations` (поле и правило), значения не возвращаются.
- Ошибки `EnqueueMessage`: `UNAUTHENTICATED` (нет machine-токена), `PERMISSION_DENIED` (нет audience/scope), `INVALID_ARGUMENT` (лимиты, `scheduled_at`, content, `account_id` не положительный bigint), `NOT_FOUND` (аккаунта нет или удалён), `FAILED_PRECONDITION` (аккаунт отключён или нет подтверждённого контакта нужного канала), `UNAVAILABLE`/`DEADLINE_EXCEEDED` (результат мутации неизвестен: повторить с тем же ключом).
- Deadlines: `EnqueueMessage` 3 с, `GetMessageStatus` 2 с.
- `GetMessageStatus`: `PENDING` — записи есть, `ProcessedAt` не заполнен; `SENT` — `ProcessedAt` заполнен; `NOT_FOUND` — записи нет (удалена после успеха, после пятой неудачи или не существовала, либо принадлежит другому caller). Это значение поля при gRPC `OK`, а не статус `NOT_FOUND`. Ответ не содержит адресов, тела, секретов; статус не гарантирован после очистки.
- Permission mapping: `EnqueueMessage` и `GetMessageStatus` — machine-клиенты Folio и Fit, audience `identity-messaging` (предложение; существующее имя в каталоге Identity не зафиксировано), scope `identity.messages.send` для Enqueue и `identity.messages.read-own` для статуса (предложение). Права по ролям не проверяются: роли — для сотрудников.

### Semantic notes: роли и допуск

- Allowlist `accounts.roles`: `identity.owner`, `identity.admin`, `folio.admin`, `folio.viewer`, `fit.operator`, `fit.viewer`, `billing.admin`, `billing.viewer`. Проверка — сервером Identity в той же транзакции: неизвестная роль, дубликат или пустая строка — `INVALID_ARGUMENT`; не более 8 ролей; порядок не значим.
- `ReplaceAccountRoles` заменяет весь массив; пустой массив снимает все роли. Роль `identity.owner` обязательна у вызывающего оператора; `PERMISSION_DENIED` иначе. Требуется свежий UV (step-up: повторный вход с `max_age=0` и UV passkey), `MutationContext.reason` 1–512 символов, `mutation_id` для идемпотентности, `expected_revision` — при расхождении `ABORTED`. Снятие `identity.owner` с последнего владельца — `FAILED_PRECONDITION`. Отдельного события изменения ролей нет.
- `GetAccountRoles`: scope `identity.accounts.read`, роль `identity.admin` или `identity.owner`. `AccountReadService` роли не отдаёт.
- Роли попадают в токен сотрудника многозначным claim `role` (OpenIddict `Claims.Role`; предложение владельцу). Каждый продукт сопоставляет роль с операциями сам.
- `GetAccessContext`: вызывает Backoffice.Server на каждом защищённом запросе (кеш допуска не допускается); machine audience `identity-staff`, scope `identity.staff.authorize`; deadline 2 с. `admitted = true`, если аккаунт активен, у него есть хотя бы одна роль из allowlist, есть staff session (не recovery-only) и подтверждён UV. `user_verified_at` — время последнего UV passkey; вызывающий сам сравнивает его с окном step-up (предложение: 2 минуты). Недопуск — `OK` с `admitted = false` и `error_code`; неверный machine-токен — `UNAUTHENTICATED`/`PERMISSION_DENIED`; недоступность — fail closed.

### Semantic notes: Identity admin (permission mapping)

Правило: machine scope проверяет Identity по токену Backoffice.Server; роль оператора — по claim `role` токена оператора. `identity.owner` включает права `identity.admin`. Записи требуют step-up UV, кроме указанного.

| RPC | Scope | Роль оператора |
| --- | --- | --- |
| `AccountAdminService` List/Get, `ListExternalIdentities`, `GetAccountRoles` | `identity.accounts.read` | `identity.admin` или `identity.owner` |
| `UpdateAccount`, `BlockAccount`, `UnblockAccount`, `DeleteAccount`, `UnlinkExternalIdentity` | `identity.accounts.write` | `identity.admin` или `identity.owner` |
| `ReplaceAccountRoles` | `identity.accounts.write` | только `identity.owner` |
| `ContactAdminService.ListContactPoints` | `identity.accounts.read` | `identity.admin` или `identity.owner` |
| `SessionAdminService.ListPasskeys` | `identity.accounts.read` | `identity.admin` или `identity.owner` |
| `RevokeAccountSessions`, `RevokePasskey` | `identity.sessions.revoke` | `identity.admin` или `identity.owner` |
| `MessageAdminService` List/Get | `identity.messages.read` | `identity.admin` или `identity.owner` |
| `IdentityOperationsService.ListWorkers`, `GetMessageQueueOverview` | `identity.workers.read` | `identity.admin` или `identity.owner` |
| `ListClients`, `GetClient` | `identity.clients.manage` | `identity.admin` или `identity.owner` |

Блокировка аккаунта останавливает только вход в Identity. Deadlines: чтение 2 с, мутация 5 с. Ошибки: `ABORTED` при расхождении `expected_revision`, `NOT_FOUND`, `FAILED_PRECONDITION` (последний владелец, последний провайдер), `PERMISSION_DENIED`.

### Semantic notes: события

Тип события — строка `<домен>.<событие>.v<N>`. Отдельного поля типа в `AccountEvent` нет: тип определяется вариантом oneof `event`.

| Вариант `AccountEvent.event` | Тип |
| --- | --- |
| `created` | `elwark.identity.account.created.v1` |
| `profile_updated` | `elwark.identity.account.profile_updated.v1` |
| `disabled` | `elwark.identity.account.disabled.v1` |
| `deleted` | `elwark.identity.account.deleted.v1` |

Событие без варианта oneof получатель отклоняет (`INVALID_ARGUMENT`) и не подтверждает; неизвестный будущий вариант получатель не подтверждает как применённый.

### Semantic notes: Folio admin и Fit

Роли берутся из токена оператора (claim `role`), сопоставление выполняет Folio. Backoffice.Server вызывает Folio machine-токеном Identity; step-up для записей — как в Identity.

| Операции | Роль |
| --- | --- |
| Чтение: `OverviewService.GetOverview`; `LicenseService` `ListLicenses`, `GetLicense`, `ListFeatureOverrides`, `PreviewFeatureAccess`, `ListLicenseDevices`; `LicenseGroupService` `ListGroups`, `GetGroup`; `FeatureFlagService` `ListFlags`, `GetFlag`; `CatalogService` `ListProducts`, `GetProduct`; `ReleaseService` все четыре RPC | `folio.viewer` или `folio.admin` |
| Лицензии: `IssueGift`, `RevokeLicense`, `AssignLicenseGroup`, `SetFeatureOverride`, `ClearFeatureOverride` | `folio.admin` |
| Flags и группы: `CreateFlag`, `UpdateFlag`, `DeleteFlag`, `CreateGroup`, `UpdateGroup`, `DeleteGroup`; `CatalogService.UpdateProduct` | `folio.admin` |

- Публикация релизов в gRPC не входит: до M08 она остаётся CLI `folio-release`; роль `folio.admin` для неё в gRPC-схеме ничего не открывает (вопрос владельцу).
- `IssueGift` выдаёт подарок только на существующий локальный аккаунт Folio по `recipient_account_id`: аккаунта нет — `NOT_FOUND`. `mutation.mutation_id` — `issue_request_id` лицензии, повтор возвращает ту же лицензию. Содержимого письма в запросе нет: письмо готовит Folio и шлёт через Identity.
- `GetOverview`: `from`/`to` — окно статистики проверок обновлений (включительно, в UTC-днях); без окна — последние 30 суток; максимум 90 суток, иначе `INVALID_ARGUMENT`.
- `ListLicenses`: `account_id` — фильтр по аккаунту; `kind` — фильтр `PAID`/`GIFT`. `FeatureFlag.channels` — не более 2 значений, как в текущем сервере; `minimum_version`/`maximum_version` проверяются форматом версии Folio.
- Ошибки: `ABORTED` при расхождении `expected_revision`; `FAILED_PRECONDITION` при удалении группы по умолчанию или группы с лицензиями; `NOT_FOUND`; `PERMISSION_DENIED`. Deadlines: чтение 2 с, мутация 5 с.
- Fit: чтение (`ListConnections`, `GetConnection`, `ListSyncJobs`, `GetSyncJob`, `ListProviders`, `GetProvider`) — `fit.viewer` или `fit.operator`; `RetrySyncJob` — `fit.operator` с проверкой `connection_revision`.

### Fixtures и проверки

`tests/fixtures/<пакет.Сообщение>/{positive,negative}/*.txtpb`: 63 случая — положительные (AccountId 9007199254740993 строкой, `scheduled_at` с nanos и без поля, неизвестный enum числом, oneof не установлен) и отрицательные (удалённые поля и типы, неизвестное имя enum, число вместо строки, два варианта oneof). `tests/test_fixtures.py` выполняет `buf convert`; без `BUF` пропускается. Все 63 случая дополнительно сверены на этой машине через `protoc --encode` из Grpc.Tools (разбор text-format в C++, не `buf convert`).

### Открыто для владельца

См. отчёт K1.1: лимиты сообщений, имя claim `role`, имена scope и audience Messaging, замена `AuthorizeOperation`, судьба локального бана продукта и публикации релизов, `FeatureFlag.channels`.

## 1.0.0 — закоммичено и запушено, тег не опубликован

- Notification application удалён; репозиторий содержит только protocol source, документацию и tooling проверки.
- Native gRPC schemas Identity, Folio и Fit.
- AccountId-based MessagingService с отдельными понятиями контакта, канала и transport provider; email — первый канал.
- Safe errors, idempotent mutations, account events, staff authorization, product delivery authorization.
- Pinned submodule workflow, breaking check и .NET/Rust smoke.

27 proto / 94 RPC закоммичены и запушены; тегов и опубликованного baseline нет, готовность runtime servers этим набором не подтверждается. Каталога notification в дереве нет, его история сохранена в Git. Правки §4.1 общего файла, proto Billing, net11.0 и тег — [MIGRATION](docs/MIGRATION.md), задачи K1.1–K1.5.

Текущий .NET smoke/toolchain target10 — legacy baseline. Обязательное обновление на net11.0/SDK 11.0.100 и повторная проверка .NET 11 ↔ Rust smoke/CI — задача K1.2. [Решение владельца от 30 ноября 2026 года](docs/USER-DATA-CONTRACT-GAPS.md) передаёт локальные Account/profile/access/bans/permissions каждому продукту; Id локального Account равен IdentityAccountId. Membership-change events и lifecycle/admin polling исключены из целевого backlog. Identity надёжно публикует AccountDeleted, приложения независимо обрабатывают последствия; технические retry/ACK не означают global purge completion. Текущий draft всё ещё содержит GetApplicationMembership/MembershipAdminService и требует отдельной будущей сверки/удаления или корректировки schemas; удаление — задача K1.1. Staff read-context остаётся ограниченным будущим дополнением для Identity staff admission, без продуктовых permissions. Архивы личных данных и функции приложения для создания, ротации и восстановления копий БД не входят в release/backlog; фотоэкспорт Folio и облачное обслуживание копий БД не затронуты.
