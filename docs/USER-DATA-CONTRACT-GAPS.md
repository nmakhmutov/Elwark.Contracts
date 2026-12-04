# Сверка контрактов личного кабинета и границ продуктов

30 ноября 2026 года. [Общий design пользовательских границ](../../Elwark.Identity/docs/superpowers/specs/2026-11-29-user-account-data-boundaries-design.md), [lifecycle/admission design](../../Elwark.Identity/docs/superpowers/specs/2026-11-29-account-lifecycle-and-admission-design.md), [оркестрация](../../ELWARK-MIGRATION.md), [Contracts rollout](MIGRATION.md).

**Текущее состояние:** 27 proto / 94 RPC закоммичены и запушены, тегов нет (`VERSION` = `1.0.0`). Таблица ниже — список правок схем, которые выполняет задача K1.1 из [MIGRATION](MIGRATION.md); generated [RPC catalog](RPC.md) обновляется вместе с ними. Наличие proto не подтверждает runtime implementation. Целевые .NET hosts/adapters/libraries/tests/smoke/CI — net11.0, SDK 11.0.100 и runtime 11; перевод smoke и CI — задача K1.2.

## 1. Владельцы и browser self API

Identity владеет только общим Account, auth/security, contacts и mail. Каждый продукт владеет своим локальным Account/profile, доступом, банами, permissions и предметной функциональностью. Id локального Account равен IdentityAccountId из проверенного OIDC subject; отдельный UUID для нового product Account и cross-database FK не требуются. Предметные IDs продукта независимы.

Первый валидный обычный OIDC callback идемпотентно создаёт локальный Account продукта без второй регистрации. Повторный login не снимает локальный бан, не обходит tombstone и не восстанавливает удалённые domain data. Identity не хранит application_memberships/application_data_footprints, per-account usage ledger или список использованных продуктов. Нет центрального membership check, JIT/EnsureMembership API или admin membership events. Google Health consent/tokens/data принадлежат только Fit; локальная инициализация не создаёт consent, sync или Folio entitlement.

Identity profile/contacts/security доступны через свой HTTPS backend. Folio licenses/devices/local data delete и Fit health/local delete/status — через HTTPS backend владельца. Self handlers не используют staff Management RPC и не требуют роли сотрудника. Общий data-aggregation service не создаётся: Identity не получает product records, health values, license contents или product access state. Навигация к приложениям не доказывает их использование или допуск.

Primary login — Google/Microsoft, passkey — дополнительный фактор. Согласованное восстановление требует proof уже привязанного provider + заранее настроенный TOTP (6 цифр, шаг 30 с, допуск ±1 шаг) либо single-use recovery code и даёт только recovery session до нового passkey с UV. Recovery-only proof не открывает обычный app access, staff admission/grants. Contact verification не login; email/password signup/signin/magic links исключены. Self recovery handlers локальны Identity, публичный ResetMfa gRPC не нужен.

Security/recovery/delete/status формы группируются в существующем разделе «Безопасность» владельца; общие формы продукта открывают Identity ссылкой. Local Fit data delete сохраняет общий Identity Account/session и локальный Fit Account/preferences, отключает sources, удаляет tokens/history, повышает generation и не запускает backfill без нового явного consent. Customer profile-close/reopen как отдельные функции не входят в scope.

SelfDataExport исключён полностью: archive/download API/jobs/storage/templates/tests не входят в текущий или optional backlog; фотоэкспорт Folio не затронут. Копии БД обслуживает облако; application RPC/jobs создания, ротации и восстановления копий БД и правило пяти копий не создаются.

## 2. AccountDeleted: событие вместо оркестрации продуктов

При удалении общего Account Identity надёжно публикует AccountDeleted (в существующем event draft — typed account.deleted). Каждое приложение независимо обрабатывает свои последствия. Identity не отправляет product delete commands, не опрашивает cleanup status, не хранит participant snapshot/per-account participation и не определяет завершение удаления во всех продуктах. Планировавшиеся AccountDataLifecycleService.GetAccountDeletionStatus и aggregate AccountAdminService.GetAccountDeletionStatus исключены из целевого backlog.

Fixed technical event subscribers, durable per-consumer delivery evidence, retry и ACK разрешены как механизм доставки. Они не описывают использование приложений конкретным Account и не становятся application_data_footprints. Event ACK подтверждает durable application у consumer, а не завершение физической очистки. Отсутствие ACK означает pending delivery/retry у конкретного технического consumer, а не состояние глобального product purge.

Product receiver сохраняет event/inbox, tombstone и cleanup intent своей транзакцией. Локальные generation guards, retry/idempotency и запрет позднего callback/job/write принадлежат продукту. Неизвестный Account не создаётся при получении события ради профиля; минимальный tombstone/inbox допустим для предотвращения поздней инициализации. Продукт сам определяет local cleanup/retention и показывает собственный статус, если это предусмотрено его интерфейсом.

Identity self/admin deletion status отражает только собственное удаление Account и evidence публикации/доставки события. Mutation receipt/commit и ACK не обещают немедленного глобального стирания. Если предусмотрен operation-bound status-only receipt после отзыва сессий, его scope также ограничен Identity deletion/event evidence. AccountAdminService.DeleteAccount использует тот же Identity deletion/event path с отдельной staff authorization (audit административных действий в Backoffice), без обхода местных product policies.

Folio самостоятельно сохраняет свою policy: revoke+purge всех paid/unpaid licenses/keys/activations без восстановления entitlement после recovery/повторной регистрации. Это Folio-owned обработка AccountDeleted; Identity и Fit не управляют её шагами. Local Fit delete не затрагивает Folio.

**Acceptance будущих handlers:** durable publish/retry при outage, duplicate/reordered events, ACK-before-cleanup, late provider webhook/sync/OIDC callback и отсутствие восстановления данных. Проверять местные последствия отдельно от Identity event delivery. Не создавать global completion gate или lifecycle polling ради этих проверок.

## 3. Сверка существующего draft до release

| Draft / область | Целевая граница и дальнейшее действие |
| --- | --- |
| AccountReadService.GetAccount | Только safe общий Account/profile/state без contacts/product records; чтение не создаёт product Account |
| GetApplicationMembership, MembershipAdminService.ListMemberships/EnsureMembership/DisableMembership | Устаревшая центральная модель; удалены K1.1 вместе с `MembershipSummary` и `Membership` |
| SessionAdminService.ListSessions/RevokeSession, SessionSummary | Удалены K1.1 (решение владельца «только общий отзыв»); собственная sessions entity/table/store и список/выборочный отзыв входов не создаются |
| SessionAdminService.RevokeAccountSessions | Сохраняется: разрешённый staff + fresh UV, ротация Account.SecurityStamp и отзыв OpenIddict user authorizations/tokens, transaction/idempotency; self «Выйти везде» — локальный HTTPS handler Identity, без staff RPC |
| StaffAdminService.ListGrants/GrantRole/RevokeGrant/GetEffectivePermissions, StaffGrant, StaffGrantChanged | Исключённая модель grant rows/динамических permissions; удалены K1.1. Identity хранит только accounts.roles string[]/text[] с фиксированными кодами |
| AccountAdminService.GetAccountRoles/ReplaceAccountRoles | Чтение/замена массива строк по AccountId из карточки Backoffice (добавлено K1.1). Fixed allowlist, замена только `identity.owner`, fresh UV/reason (audit in Backoffice), concurrency/idempotency и last-owner guard; без grantId/applicationId assignment. Allowlist и claim `role` — [README](../README.md) и [CHANGELOG](../CHANGELOG.md) |
| IdentityOperationsService.ListAuditEvents, AuditEventSummary, identity.audit.read | Исключены из Identity target и удалены K1.1: административный журнал принадлежит Backoffice.Server и его собственной БД |
| AccountEventsReceiverService | AccountDeleted и необходимые shared account/security events без contacts. Нет admin membership-change event и `StaffGrantChanged`; события не создают product profiles; тип события `<домен>.<событие>.v<N>` |
| MessagingService | Готовое content/AccountId/key/обязательный `scheduled_at`; first accepted wins, без hash/type/source ID; `GetMessageStatus` = pending/sent/not_found; `CheckDelivery` и отмена/повтор удалены K1.1. Простая retry policy: Attempts0, failures1…4 →now+1мин,5 →safe log/delete; success →ProcessedAt и ближайший cleanup без часового ожидания. Техническая ошибка попытки учитывается как failure. DeliveryState/message_attempts/NextAttemptAt/unknown reconciliation не создаются |
| Billing | Новые 4 proto Billing (checkout, receipts, события, admin) — задача K1.4 в [MIGRATION](MIGRATION.md); Identity вызывает `ListReceipts`/`GetReceipt` для «Покупки»; платёжный `commerce_service.proto` Folio удалён K1.1 |
| Product admin RPC | Backoffice.Server может вызывать продукт напрямую; продукт проверяет свои access/bans/permissions и independently authorizes operation. Identity staff admission/security — отдельная проверка |

`StaffAuthorizationService.AuthorizeOperation` заменён K1.1 на `GetAccessContext`: Identity отдаёт только допуск, сессию и UV; Identity-authoritative permissions относятся к Identity, product permission policy принадлежит продукту.

Folio/Fit вызывают Identity и Billing, без прямых RPC между продуктами; Billing вызывает продукты (`HandleBillingEvent`), Identity вызывает Billing (`ListReceipts`, `GetReceipt`). Identity.Worker вызывает зарегистрированные delivery callbacks/event receivers, Backoffice — разрешённые product admin API. Native gRPC/TLS остаётся private transport; browser/OIDC/provider API/callbacks/webhooks — HTTPS.

### 3.1. Parity существующих Folio grant-change notifications

provider_events исключена решением владельца: mail/SMS delivery/bounce/complaint webhook history/store/endpoint/jobs не создаются. Успех send достаточен для ProcessedAt; простые пять неудач не зависят от входящих provider событий. Старые MessageStatus.delivered/bounced и reconciliation declarations удалены K1.1; integration AccountEvents/inbox и OAuth/Health callbacks не удаляются.

Отмена сообщений исключена: не создавать CancelMessage/административный CancelMessageRequest handlers, state или UI. Соответствующие draft RPC/request/response и MESSAGE_STATUS_CANCELLED удалены K1.1; EnqueueMessage/GetMessageStatus сохраняются; status выводится из ProcessedAt, обязательный Payload jsonb NOT NULL хранится до удаления всей строки. Product authorization deny и transport cancellation сохраняют свою отдельную семантику.

Последнее уточнение очереди: Identity Payload — типизированный jsonb NOT NULL без прикладного шифрования. Успешный provider acceptance ставит ProcessedAt; обработанная строка не отправляется снова и удаляется существующим Worker cleanup ближайшим проходом без минимального часового хранения. После физического удаления GetMessageStatus возвращает NOT_FOUND, caller/key можно использовать заново; replay гарантирован только пока строка существует. Контракт не обещает часовой доступности успешного статуса. Pending без age TTL, failure1…4 с минутным retry/failure5 log+delete сохраняются. Отдельный verification-token store не нужен: после успешной отправки/удаления письма новый явный запрос подтверждения создаёт новую ссылку. Текущие proto/generated catalog и runtime-код здесь не меняются.

Последняя retry policy владельца: message_attempts и предложенная DeliveryState/ProviderData JSONB не нужны. Достаточно Attempts integer0: любой failure/exception/timeout увеличивает число неудач;1…4 →ScheduledAt=server now+1минута,5 →safe ILogger error и немедленное удаление row/content/key. Success →ProcessedAt и удалить ближайшим проходом cleanup после успеха. Worker меняет ScheduledAt, а повтор client caller/key не переносит его и не сбрасывает Attempts. Отдельные NextAttemptAt, durable attempt rows/message leases/fencing/frozen snapshot/reconciliation не prerequisite; дубли при lost provider ACK/crash допустимы. RequestMessageReconciliation и старые обязательные delivery_unknown/delivered/bounced/failed-history semantics текущего draft пересмотреть до I4/I5/I7 freeze. `RetryMessageRequest` удаляется (решение владельца: ручного повтора нет); `GetMessageStatus` возвращает `pending` (нет ProcessedAt), `sent` (есть ProcessedAt) или `not_found` (удалено или не было). Текущие proto/generated catalog остаются неизменными.

Запланированная отправка: в EnqueueMessage добавлен K1.1 обязательный scheduled_at Timestamp с presence/UTC semantics. Отсутствие даты — INVALID_ARGUMENT для нового ключа; scheduled_at <= now — доступно сразу, будущее — не раньше указанного времени; очередь и retry могут задержать фактическую отправку. Тихих часов нет. Это не message expires_at/TTL. Повтор существующего caller/key игнорирует новую дату и возвращает первое задание. ProcessedAt/cleanup после успеха без часового ожидания не зависят от ScheduledAt до фактического provider acceptance. Новый field number/schema correction/review/release/pin ещё не выполнены; текущие proto/generated catalog не меняются.

Message retention согласован отдельно от провайдерского retry window: message expires_at/deadline/TTL нет, до успешной отправки хранится. ProcessedAt фиксируется по положительному provider acceptance (почта/SMS/другой канал), не delivered/read; ближайшим проходом cleanup после успеха удаляются вся запись/content/idempotency_key, без tombstone, повторное использование ключа разрешено. Текущий EnqueueMessageResponse.expires_at и MessageStatus.expired требуют correction/review/release вместе с новым content/channel wire; proto/generated catalog сейчас не изменены. Ошибки/unknown не разрешают success cleanup, late webhook не восстанавливает очищенную запись. При lost Enqueue ACK и позднем повторе после purge возможна повторная доставка: dedupe существует только пока есть запись.

Существующее Folio local grant-change notification сохраняется: Folio готовит безопасное содержимое сам и отправляет AccountId/key/ready content, не получает email/provider credentials. В K0 и до B6 freeze сопоставить source trigger, recipient ownership, готовый текст, outbox key/resource binding, callback и новый Contracts release. Прежний EnqueueMessage business oneof/FolioLicenseIssued/FolioLicenseKey/FitSyncAttention не покрывает новый ready-content target и должен быть пересмотрен.

Новый business payload/type для grant-change не требуется: все product письма передаются готовым channel content, а внутренние Identity contact/security content готовятся Identity handlers. Новый формат content/channel и key+AccountId callback ещё review/release до I4/I8/B6 freeze; parity существующего уведомления проверить на этом формате без центрального product template registry. Повтор caller/key возвращает первый результат независимо от тела; текущие 27proto/94RPC не являются целевым контрактом.

## 4. Будущий StaffAuthorizationService.GetAccessContext

GetAccessContext добавлен K1.1 в StaffAuthorizationService только для Identity admission/session/UV context. Review и release требуются до freeze зависящих B1/B2/I7 flows. Метод не содержит product permissions, не заменяет authorization защищённых mutations и не добавляет новые roles.

Уточнение хранения/политики ролей: назначенные строки берутся из актуального accounts.roles; никаких отдельных StaffGrant entities или динамического permission store. Фиксированный role-to-operation mapping выполняется кодом Backoffice и защищённых API. При пересмотре GetAccessContext role context ограничивается нужными фиксированными Identity ролями текущего оператора; это не GetEffectivePermissions произвольного аккаунта/продукта и не role catalog CRUD. Изменения ролей выполняются только защищённым AccountAdmin API из Backoffice, public self/profile replies массив административных ролей не распространяют.

| Сторона | Семантика |
| --- | --- |
| Caller | Зарегистрированный Backoffice.Server machine client, identity-staff audience и отдельный identity.staff.context scope |
| Request | operator_access_token текущего пользователя; без targetAccountId, user-declared roles или списка product permissions |
| Reply | admitted, verified operator AccountId/staffSessionId, актуальный Identity security/admission context, safe deny/confirmation metadata; Identity permissions только для Identity domain |
| Identity checks | Active общий Account, роль из allowlist `accounts.roles` и действительная UV staff session; authoritative Identity DB state |
| Product checks | Product access, bans и domain permissions проверяет сам product backend по собственной policy; Backoffice presentation получает их у соответствующего владельца |

Operator token — secret, не логируется. Customer token/неподходящая audience не становятся staff proof. Bad machine auth → UNAUTHENTICATED/PERMISSION_DENIED; недопущенный operator → safe denied; dependency outage → UNAVAILABLE/fail closed. Fresh confirmation опасных действий остаётся server policy, read context не продлевает staff session. Первый login не назначает роли и не обходит отдельный staff admission gate.

Отдельного Identity session registry/store нет: staffSessionId/sid в proof/reply — protocol correlation, не FK на новую таблицу sessions. Проверяются защищённые authentication/UV timestamps, current Account.Status/SecurityStamp, OpenIddict token validity и текущие роли из `accounts.roles`. Общий отзыв делает старый staff proof недействительным при проверке Identity. Уже выданные JWT у продуктов с локальной проверкой подписи живут по expiry/online validation policy владельца; продуктовые BFF cookies отдельно управляются продуктом. Формат proof и mapping токенов/cookie должны сохранить absolute/idle/fresh-UV checks в I3/I7 acceptance; удаление business table не отменяет этих проверок.

## 5. Порядок дальнейшей реализации

U0/K0: согласовать границы и сверить устаревшие draft methods/fields → будущая правка schemas/catalog и review → K1: проверенный release/descriptor/changelog → owner server adapters → consumer update/pin → integration evidence. Для опубликованного baseline учитывать wire compatibility и package major; текущий draft ещё не опубликован. Этапы закрываются задачами K0–K3 из [MIGRATION](MIGRATION.md).

U1/self profile и product local data delete не требуют центральных membership или lifecycle-status RPC. U4 проверяет Identity deletion/durable event publication и независимые product handlers; M10 не вводит per-account participant coverage, aggregate cleanup polling или global completion promise.
