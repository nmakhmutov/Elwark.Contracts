# Changelog

## Не выпущено: K1.1 — правки схем по §4.1 общего файла

27 proto / 94 RPC черновика превращены в 21 proto / 62 RPC. `VERSION` не менялся (выпуск — K1.5). Тегов нет, поэтому wire-совместимость с черновиком не требовалась: удалённые поля и RPC убраны без `reserved`, номера полей переупорядочены компактно. `docs/RPC.md` переписан вручную по текущим proto (62 RPC). Buf на машине разработки не запускался: `buf format`, `buf lint` и `buf build` проверяет владелец.

### Удалено

- `proto/elwark/communication/v1/message_delivery_authorization_service.proto` (`CheckDelivery`): Identity продуктам не звонит.
- `proto/elwark/identity/admin/v1/membership_admin_service.proto`, `AccountReadService.GetApplicationMembership`, `MembershipSummary`, `Membership`, фильтр `application_id` в `ListAccountsRequest`.
- `proto/elwark/identity/admin/v1/staff_admin_service.proto` (`StaffAdminService`, `StaffGrant`), `StaffGrantChanged` в `AccountEvent`.
- `SessionAdminService.ListSessions`/`RevokeSession`, `SessionSummary` (остались `RevokeAccountSessions`, `ListPasskeys`, `RevokePasskey`).
- Audit: `IdentityOperationsService.ListAuditEvents`, `AuditEventSummary`, Fit `OperationsService.ListAuditEvents`, `OperationAuditEvent`, Folio `audit_service.proto`. Административный audit ведёт только Backoffice.Server.
- Сообщения: `MessagingService.CancelMessage`, `MessageAdminService.RetryMessageRequest`/`CancelMessageRequest`/`RequestMessageReconciliation`, `MESSAGE_STATUS_CANCELLED`/`EXPIRED`/`DELIVERY_UNKNOWN` и остальные промежуточные статусы, `expires_at`, `source_message_id`, `source_occurred_at`, `channel_code` запроса, business oneof (`FolioLicenseIssuedV1`, `FolioLicenseKeyV1`, `FitSyncAttentionV1`), hash и `message_type` (`error_code`, `revision`, `updated_at` и `message_type` убраны из `MessageRequestSummary`), счётчик `unknown` очереди.
- `StaffAuthorizationService.AuthorizeOperation` (поля `operator_access_token`, `permission`, `operation_hash`, `permissions_revision`, `decision_id`) заменён на `GetAccessContext`.
- Folio: `commerce_service.proto` (заказы, платёжные события, провайдеры, правила маршрутизации), цены и валюты (`ListPrices`/`GetPrice`/`CreatePrice`/`UpdatePrice`/`DeletePrice`, `Price`, `ProviderPriceMapping`, `default_currency`), `ListValidationEvents`, `ListDesktopRegistrations` (`RegistrationSummary`), `registered_build_id`, `machine_label`, `source` лицензии, счётчики заказов и платёжных событий в overview.
- `proto/elwark/folio/admin/v1/product_account_service.proto` целиком: по задаче 07 аккаунты и роли — Identity, лицензии аккаунта — фильтр `ListLicenses`, Folio не отдаёт имена и контакты; локальный аккаунт Folio хранит только `id` (= AccountId Identity), `created_at`, `disabled_at`. Лицензии аккаунта читает `ListLicenses` с `account_id`. RPC локального бана (`SetProductAccess`) в список задачи 07 не входит и не добавлен (вопрос владельцу).

### Добавлено и изменено

- `MessagingService.EnqueueMessage`: `account_id`, `idempotency_key`, `scheduled_at` (Timestamp с presence, обязателен), `oneof content { EmailContent email }` (`subject`, `text`, `optional html`). `MessagingService.GetMessageStatus` возвращает `MessageStatus` `PENDING` / `SENT` / `NOT_FOUND` и `processed_at` (только для `SENT`). `EnqueueMessageResponse`: `message_id`, `status`, `accepted_at`, `replayed`.
- `AccountAdminService.GetAccountRoles` и `ReplaceAccountRoles` (`AccountRoles`: `account_id`, `repeated string roles`, `revision`).
- `StaffAuthorizationService.GetAccessContext`: пустой запрос (личность — из делегированного токена в `authorization`), ответ — только допуск Identity, сессия и UV; без product permissions и ролей.
- `elwark.folio.admin.v1` под задачу 07: `LicenseKind` (`PAID`, `GIFT`), `issued_by`, `LicenseService.ListLicenseDevices` (устройства лицензии с последней версией, сборкой, каналом, ОС и архитектурой), `PreviewFeatureAccess` по `version` и `channel`, `FeatureFlag.channels`, `Product` без валюты (`default_seats`), `OverviewService.GetOverview` с `VersionStat` и окном `from`/`to`, `ReleaseDetails` без регистраций; статусы лицензии, релиза и очистки — enum (`LicenseStatus`, `ReleaseStatus`, `CleanupStatus`); `EffectiveFeature` с `EffectiveFeatureSource` вместо `FeatureOverride` в `PreviewFeatureAccessResponse`.
- `MessageAdminService` и `IdentityOperationsService` оставлены только для чтения очереди, воркеров и клиентов; `MessageRequestSummary` получил `scheduled_at`, `processed_at` и `MessageStatus`.
- Репозиторий сведён к контрактам и общему документу взаимодействия (решение владельца 2026-12-04): удалены `tests/` (smoke, Python-тесты, fixtures), `tools/`, `toolchain.lock.json`, `examples/`; `.github/workflows/contracts.yml` — один job с `buf format`, `buf lint`, `buf breaking`; `docs/RPC.md` ведётся вручную.

### Semantic notes: сообщения

- Порядок проверок `EnqueueMessage`: machine-аутентификация и scope, поиск записи по (caller, `idempotency_key`), и только затем валидация нового запроса. Известный ключ возвращает первый результат (`replayed = true`) без сравнения тела, `account_id`, content и `scheduled_at`; первый принятый запрос побеждает. Другой caller чужой результат не получает. После удаления записи ключ можно использовать заново; lost ACK и crash могут дать дубль письма.
- `scheduled_at`: абсолютное UTC-время «не раньше»; значение `<=` серверного now означает отправку сразу, будущее ждёт в общей очереди. Отсутствие поля для нового ключа — `INVALID_ARGUMENT` (нарушение `scheduled_at`), серверного значения по умолчанию нет. Тихих часов нет: продукт сам выбирает время.
- Content: oneof `content` не установлен для нового ключа — `INVALID_ARGUMENT`. Адрес, провайдера, канал и отправителя выбирает Identity; запрос их не содержит.
- Ошибки `EnqueueMessage`: `UNAUTHENTICATED` (нет machine-токена), `PERMISSION_DENIED` (нет audience/scope), `INVALID_ARGUMENT` (лимиты, `scheduled_at`, content, `account_id` не положительный bigint; детали в `ErrorDetail.violations`, значения не возвращаются), `NOT_FOUND` (аккаунта нет или удалён), `FAILED_PRECONDITION` (аккаунт отключён или нет подтверждённого контакта нужного канала), `UNAVAILABLE`/`DEADLINE_EXCEEDED` (результат мутации неизвестен: повторить с тем же ключом).
- Deadlines: `EnqueueMessage` 3 с, `GetMessageStatus` 2 с.
- `GetMessageStatus`: `PENDING` — запись есть, `ProcessedAt` не заполнен; `SENT` — `ProcessedAt` заполнен; `NOT_FOUND` — записи нет (удалена после успеха или после пятой неудачи, не существовала либо принадлежит другому caller). Это значение поля при gRPC `OK`, а не статус `NOT_FOUND`. Ответ не содержит адресов, тела, секретов; статус после очистки не гарантирован.
- `MessageAdminService.ListMessageRequests`: поле `status` отсутствует — фильтра нет, возвращаются все записи; явное `UNSPECIFIED` — `INVALID_ARGUMENT` (общее правило необязательных enum-фильтров — «общие лимиты»); значение `NOT_FOUND` в фильтре — `INVALID_ARGUMENT`.
- Permission mapping: `EnqueueMessage` — machine-клиенты Folio и Fit, audience `identity-messaging`, scope `identity.messages.send`; `GetMessageStatus` — тот же audience, scope `identity.messages.read-own`. Роли не проверяются.

### Semantic notes: общие лимиты

Лимиты ниже утверждены владельцем 2026-12-04. Нарушение любого — `INVALID_ARGUMENT` с `ErrorDetail.violations` (поле и правило).

- `PageRequest`: `page` ≥ 1, `page_size` 0 → 25, максимум 100 (больше — `INVALID_ARGUMENT`), `query` ≤ 200 символов. Запрос с адресом не логируется.
- `MutationContext`: `mutation_id` — непустой UUID в нижнем регистре; `reason` 1–512 символов; `expected_revision` при расхождении — `ABORTED`.
- FieldMask (пустая маска и любой путь вне белого списка — `INVALID_ARGUMENT`): `AccountProfilePatch` — `display_name`, `first_name`, `last_name`, `locale`, `time_zone`, `avatar_uri`; `ProductPatch` — `default_seats`; `FeatureFlagPatch` — `name`, `paused`, `minimum_version`, `maximum_version`, `channels`; `UpdateGroupRequest` — `name`, `rules`.
- Folio: `product_id` 1–64 символа `[a-z0-9-]`; `flag_id` 1–64 `[a-z0-9._-]`; `name` флага и группы 1–128 символов; `version` — формат версий Folio, не длиннее 32 символов; `channel` 1–32 `[a-z0-9-]`, у флага не более 2 каналов без повторов; `seats` и `default_seats` 1–100; `major_version` 1–999; правил в группе не более 200.
- Identity: `roles` не более 8 значений; `display_name` 1–128, `locale` не длиннее 35, `time_zone` не длиннее 64, `avatar_uri` не длиннее 2048 символов.
- Необязательные enum-фильтры (`optional` enum в запросах списков): поле отсутствует — фильтра нет; явное значение `UNSPECIFIED` — `INVALID_ARGUMENT`. Правило единое для Identity и Folio.
- Deadlines: чтение 2 с, `BatchGetAccounts` 3 с, `EnqueueMessage` 3 с, мутация 5 с, `GetAccessContext` 2 с, `DeliverAccountEvent` 3 с.

### Semantic notes: личность оператора и допуск

Решение владельца 2026-12-04 (token exchange, RFC 8693, master §2.3): Backoffice.Server обменивает access-токен сотрудника в Identity на короткоживущий делегированный токен с audience конкретного admin-API: `sub` — AccountId оператора, `act` — клиент Backoffice.Server, claim ролей `role`. Токен передаётся в metadata `authorization` каждого admin gRPC-вызова; набор metadata остаётся `authorization`, `traceparent`, `x-request-id`. Сервис проверяет подпись и audience, берёт `sub` как actor (например `issued_by`) и роли из токена. Actor из полей запроса и произвольных заголовков не принимается, токенов в схемах нет; сырой токен сотрудника не пересылается.

- Allowlist `accounts.roles`: `identity.owner`, `identity.admin`, `folio.admin`, `folio.viewer`, `fit.operator`, `fit.viewer`, `billing.admin`, `billing.viewer`. Проверка Identity в той же транзакции: неизвестная роль, дубликат или пустая строка — `INVALID_ARGUMENT`; не более 8 ролей; порядок не значим.
- `ReplaceAccountRoles` заменяет весь массив (пустой снимает все роли) и возвращает `AccountRoles` с новым `revision`. Требуется роль `identity.owner` в делегированном токене, иначе `PERMISSION_DENIED`; свежий UV (step-up), `mutation_id`, `reason`; расхождение `expected_revision` — `ABORTED`; снятие `identity.owner` с последнего владельца — `FAILED_PRECONDITION`. Отдельного события изменения ролей нет.
- Роли в токене — многозначный claim `role` (OpenIddict `Claims.Role`). `AccountReadService` роли не отдаёт.
- `GetAccessContext`: запрос пустой; личность берётся из делегированного токена (audience `identity-staff`, `sub`, `sid`) в `authorization`. Backoffice.Server вызывает метод на каждом защищённом запросе, кеш допуска не допускается; deadline 2 с. `admitted = true`, если аккаунт активен, есть хотя бы одна роль из allowlist, есть staff session (не recovery-only), UV подтверждён. `user_verified_at` — время последнего UV passkey; вызывающий сам сравнивает его с окном step-up (2 минуты) перед опасной записью. Роли и product permissions в ответе нет.
- `GetAccessContextResponse.error_code` задан только при `admitted = false`; значения: `not_admitted` (общий отказ), `no_role` (нет роли из allowlist), `account_disabled`, `recovery_only`, `session_expired`, `uv_required`. Recovery-only принципал отклоняется уже на обмене токена и до `GetAccessContext` не доходит, значение `recovery_only` оставлено как защитное. Неизвестное значение трактуется как недопуск. Недопуск — gRPC `OK` с `admitted = false`; невалидный токен или audience — `UNAUTHENTICATED`/`PERMISSION_DENIED`; недоступность — fail closed.

Audience и scope (утверждены владельцем 2026-12-04). Admin-audience выдаются только через exchange для Backoffice.Server; machine-токены продуктов их не получают.

| Audience | Scope | Кто получает | Назначение |
| --- | --- | --- | --- |
| `identity-admin` | `identity.admin.accounts.read`, `identity.admin.accounts.write`, `identity.admin.roles.write`, `identity.admin.contacts.read`, `identity.admin.sessions.revoke`, `identity.admin.messages.read`, `identity.admin.workers.read`, `identity.admin.clients.read` | exchange для Backoffice.Server | Identity admin RPC |
| `identity-staff` | `identity.staff.context` | exchange для Backoffice.Server | `GetAccessContext` |
| `identity-accounts` | `identity.accounts.read` | machine-клиенты Folio и Fit | только `AccountReadService` |
| `identity-messaging` | `identity.messages.send`, `identity.messages.read-own` | machine-клиенты Folio и Fit | `MessagingService` |
| `folio-admin` | `folio.admin.read`, `folio.admin.write` | exchange для Backoffice.Server | Folio admin RPC |
| `fit-admin` | `fit.admin.read`, `fit.admin.write` | exchange для Backoffice.Server | Fit admin RPC |
| `folio-events` | `folio.account-events.receive` | machine-токен Identity.Worker | `AccountEventsReceiverService` Folio |
| `fit-events` | `fit.account-events.receive` | machine-токен Identity.Worker | `AccountEventsReceiverService` Fit |

Billing admin и audience приёмника событий Billing (`billing-events`, `billing.account-events.receive`) добавятся вместе с proto Billing (K1.4).

### Semantic notes: Identity admin (permission mapping)

Scope проверяется по делегированному токену с audience `identity-admin`; роль — по claim `role` того же токена. `identity.owner` включает права `identity.admin`. Записи требуют step-up UV, кроме указанного.

| RPC | Scope | Роль |
| --- | --- | --- |
| `AccountAdminService` `ListAccounts`, `GetAccount`, `ListExternalIdentities`, `GetAccountRoles` | `identity.admin.accounts.read` | `identity.admin` или `identity.owner` |
| `UpdateAccount`, `BlockAccount`, `UnblockAccount`, `DeleteAccount`, `UnlinkExternalIdentity` | `identity.admin.accounts.write` | `identity.admin` или `identity.owner` |
| `ReplaceAccountRoles` | `identity.admin.roles.write` | только `identity.owner` |
| `ContactAdminService.ListContactPoints` | `identity.admin.contacts.read` | `identity.admin` или `identity.owner` |
| `SessionAdminService.ListPasskeys` | `identity.admin.accounts.read` | `identity.admin` или `identity.owner` |
| `RevokeAccountSessions`, `RevokePasskey` | `identity.admin.sessions.revoke` | `identity.admin` или `identity.owner` |
| `MessageAdminService` `ListMessageRequests`, `GetMessageRequest` | `identity.admin.messages.read` | `identity.admin` или `identity.owner` |
| `IdentityOperationsService` `ListWorkers`, `GetMessageQueueOverview` | `identity.admin.workers.read` | `identity.admin` или `identity.owner` |
| `ListClients`, `GetClient` | `identity.admin.clients.read` | `identity.admin` или `identity.owner` |

Блокировка аккаунта останавливает только вход в Identity. Ошибки: `ABORTED` при расхождении `expected_revision`, `NOT_FOUND`, `FAILED_PRECONDITION` (последний владелец, последний провайдер), `PERMISSION_DENIED`.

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

Folio проверяет делегированный токен: audience `folio-admin`, `sub` как actor (`issued_by` подарка), роли из claim `role`; сопоставление с операциями — в коде Folio.

| Операции | Scope | Роль |
| --- | --- | --- |
| Чтение: `OverviewService.GetOverview`; `LicenseService` `ListLicenses`, `GetLicense`, `ListFeatureOverrides`, `PreviewFeatureAccess`, `ListLicenseDevices`; `LicenseGroupService` `ListGroups`, `GetGroup`; `FeatureFlagService` `ListFlags`, `GetFlag`; `CatalogService` `ListProducts`, `GetProduct`; `ReleaseService` все четыре RPC | `folio.admin.read` | `folio.viewer` или `folio.admin` |
| Лицензии: `IssueGift`, `RevokeLicense`, `AssignLicenseGroup`, `SetFeatureOverride`, `ClearFeatureOverride` | `folio.admin.write` | `folio.admin` |
| Flags, группы, продукт: `CreateFlag`, `UpdateFlag`, `DeleteFlag`, `CreateGroup`, `UpdateGroup`, `DeleteGroup`, `CatalogService.UpdateProduct` | `folio.admin.write` | `folio.admin` |

- Публикация релизов в gRPC не входит: до M08 она остаётся CLI `folio-release`.
- `IssueGift` выдаёт подарок только на существующий локальный аккаунт Folio по `recipient_account_id`: аккаунта нет — `NOT_FOUND`. `mutation.mutation_id` — `issue_request_id` лицензии, повтор возвращает ту же лицензию. `issued_by` — `sub` делегированного токена. Содержимого письма в запросе нет.
- Статусы — enum: `LicenseStatus` (`ACTIVE`, `REVOKED`), `ReleaseStatus` (`PUBLISHED`, `WITHDRAWN`), `CleanupStatus` (`PENDING`, `DELETED`, `FAILED`); явное `UNSPECIFIED` в фильтре — `INVALID_ARGUMENT`, отсутствие поля — без фильтра. `PreviewFeatureAccess` возвращает `EffectiveFeature` (`flag_id`, `enabled`, `source`: `DEFAULT`, `GROUP`, `OVERRIDE`).
- `GetOverview`: `from`/`to` — окно статистики проверок обновлений (включительно, UTC-дни); без окна — последние 30 суток; максимум 90 суток, иначе `INVALID_ARGUMENT`.
- Ошибки: `ABORTED` при расхождении `expected_revision`; `FAILED_PRECONDITION` при удалении группы по умолчанию или группы с лицензиями; `NOT_FOUND`; `PERMISSION_DENIED`.
- Fit: делегированный токен с audience `fit-admin`; чтение (`ListConnections`, `GetConnection`, `ListSyncJobs`, `GetSyncJob`, `ListProviders`, `GetProvider`) — scope `fit.admin.read`, роль `fit.viewer` или `fit.operator`; `RetrySyncJob` — scope `fit.admin.write`, роль `fit.operator`, с проверкой `connection_revision`.

### Решения владельца 2026-12-04 (приняты все предложения K1.1)

- Имя claim ролей `role`.
- Лимиты сообщений: `idempotency_key` 1–128 символов `[A-Za-z0-9._:/-]`; `subject` 1–255 без переводов строки; `text` 1–100000; `html` до 200000; тело запроса до 512 КиБ; `scheduled_at` не дальше 365 суток вперёд (в master верхней границы нет).
- Остальные лимиты раздела «общие лимиты» (длины идентификаторов, `seats`, `major_version`, правил в группе, полей профиля).
- Audience и scope из таблицы выше, включая `identity-messaging` и его scope, а также `folio-events`/`folio.account-events.receive` и `fit-events`/`fit.account-events.receive`.
- Значения `GetAccessContextResponse.error_code`.
- Правило необязательных enum-фильтров (отсутствие — без фильтра, явное `UNSPECIFIED` — `INVALID_ARGUMENT`).
- Не более 8 ролей и правило последнего владельца; `ReplaceAccountRoles` возвращает `AccountRoles` с `revision`.
- Окно step-up 2 минуты.
- Поля типа события на wire нет: тип определяется вариантом oneof.
- `product_account_service.proto` удалён вместе с RPC локального бана покупателя (`SetProductAccess`); по задаче 07 такой RPC в Folio admin не нужен.
- RPC `PublishRelease` нет: публикация релизов остаётся CLI `folio-release`.
- Значения enum `ReleaseStatus` (`PUBLISHED`, `WITHDRAWN`), `CleanupStatus`, `LicenseStatus`, `EffectiveFeatureSource`.
- Добавленные и сохранённые поля: `replayed`, `accepted_at`, `processed_at`; `application_id`, `channel_code`, `attempts` в `MessageRequestSummary`; `retrying` в обзоре очереди; Folio `issued_by`, `revision`, `feature_overrides`, `default_seats`, `FeatureFlag.channels` (не более 2), `maximum_version`; окно overview 30/90 суток, `active_devices`, `service_state`.
- Семантика ошибок `EnqueueMessage` и значения deadlines.

## 1.0.0 — закоммичено и запушено, тег не опубликован

- Notification application удалён; репозиторий содержит только protocol source и документацию.
- Native gRPC schemas Identity, Folio и Fit.
- AccountId-based MessagingService с отдельными понятиями контакта, канала и transport provider; email — первый канал.
- Safe errors, idempotent mutations, account events; `AuthorizeOperation` заменён на `GetAccessContext`, product delivery authorization удалён (K1.1).
- Pinned submodule workflow и breaking check.

Текст этого раздела — история черновика `5be1453` и не описывает текущие схемы (см. раздел K1.1 выше): в нём упоминались staff authorization с product permissions, product delivery authorization и membership, которых после K1.1 нет. 27 proto / 94 RPC закоммичены и запушены; тегов и опубликованного baseline нет, готовность runtime servers этим набором не подтверждается. Каталога notification в дереве нет, его история сохранена в Git. Правки §4.1 общего файла, proto Billing и тег — [MIGRATION](docs/MIGRATION.md), задачи K1.1–K1.5.

[Решение владельца от 30 ноября 2026 года](docs/USER-DATA-CONTRACT-GAPS.md) передаёт локальные Account/profile/access/bans/permissions каждому продукту; Id локального Account равен IdentityAccountId. Membership-change events и lifecycle/admin polling исключены из целевого backlog. Identity надёжно публикует AccountDeleted, приложения независимо обрабатывают последствия; технические retry/ACK не означают global purge completion. Архивы личных данных и функции приложения для создания, ротации и восстановления копий БД не входят в release/backlog; фотоэкспорт Folio и облачное обслуживание копий БД не затронуты.
