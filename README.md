# Elwark.Contracts

Общий source-of-truth внутренних gRPC-контрактов Elwark. Бывший Notification runtime удалён из рабочего дерева; история Git сохранена. Его transport-код перенесён в `Elwark.Identity/src/Identity.Infrastructure/Communication`, routing ports — в Identity.Application, модели — в Identity.Domain.

Порядок оставшихся действий описан в [Contracts migration](docs/MIGRATION.md) и [общей оркестрации](../ELWARK-MIGRATION.md). Серверный срез K1.1 содержит 21 proto и 62 RPC. Рабочее дерево с четырьмя подготовительными proto Billing содержит 25 proto и 80 RPC. Тега и опубликованного baseline пока нет (`VERSION` = `1.0.0`). Семантика описана в [CHANGELOG](CHANGELOG.md).

Общие криптографические правила всех сервисов (решение владельца 2026-12-03): [docs/CRYPTO-PROFILE.md](docs/CRYPTO-PROFILE.md).

## Состав

- `proto/elwark/common/v1` — IDs, pagination, mutations и safe errors.
- `identity/accounts/v1` — чтение профиля/статуса своего пользователя продуктами, без адресов.
- `identity/messaging/v1` — отправка **сообщения пользователю** (готовый content и обязательный `scheduled_at`) и вычисляемый статус pending/sent/not_found, без отмены и повтора; не Email-only API.
- `identity/admin/v1`, `identity/security/v1` — аккаунты/контакты/роли/passkey/очередь, `GetAccessContext` для допуска в Backoffice.
- `identity/events/v1` — durable account events; типы событий `<домен>.<событие>.v<N>`.
- `folio/admin/v1`, `fit/admin/v1` — typed контракты единого Backoffice; платежи, цены и audit в них отсутствуют (платежи и цены — Billing, audit — только Backoffice.Server).
- `billing/v1`, `billing/events/v1`, `billing/admin/v1` — четыре локально подготовленные схемы K1.4. Review владельца и выпуск ожидаются.

В [каталоге RPC](docs/RPC.md) перечислены сервисы, методы и поля запросов и ответов. Границы доступа, лимиты и роли описаны в [CHANGELOG](CHANGELOG.md). Схемы описывают интерфейсы сервисов. Готовность реализаций проверяется в репозиториях потребителей.

## Аккаунт, привязка, контакт, канал, провайдер

Для отложенной отправки обязательный `scheduled_at` (K1.1): абсолютное UTC время «не раньше». При дате, уже наступившей на момент проверки, сообщение доступно сразу, будущее ждёт в общей очереди с учётом retry. Тихих часов нет: удобное время выбирает продукт через `scheduled_at`. Повтор caller/key не переносит дату, до provider acceptance очистка успешного сообщения не начинается. Поле `scheduled_at` и готовый content внесены в `EnqueueMessageRequest` задачей K1.1; обязательность проверяется сервером (INVALID_ARGUMENT при отсутствии).

Согласованный lifecycle сообщений: нет message expires_at/TTL до отправки; ProcessedAt фиксируется по успешному provider acceptance почты/SMS/другого канала. Ближайшим проходом cleanup после успеха удаляются вся запись/content/key, после чего тот же caller/key можно использовать заново. Ошибка/unknown не разрешает success cleanup; отдельного key tombstone нет. Replay гарантирован пока запись существует, lost Enqueue ACK и поздний repeat после purge могут привести к повторной доставке. `expires_at` ответа и `MessageStatus.expired` удалены K1.1; это не изменение сроков auth/contact tokens или технического provider retry window.

Это разные понятия. Google/Microsoft identity подтверждает вход. Верифицированный контакт содержит адрес доставки. `email`, `sms`, будущий direct-message channel — delivery capability. Resend/Gmail/SendGrid — vendors одного email-канала; SMS vendor добавляется отдельно в Identity.

Primary login только Google/Microsoft, passkey — дополнительный фактор. Email/password signup/signin и magic links не входят в целевой auth. Согласованное восстановление требует proof уже привязанного provider + заранее настроенный TOTP (6 цифр, шаг 30 с, допуск ±1 шаг) либо single-use recovery code и даёт только recovery session до нового passkey с UV. Recovery proof не открывает обычный app access, staff admission или grants; contact verification не login. Эти self handlers принадлежат Identity, не новому публичному auth gRPC.

Целевой `MessagingService.EnqueueMessage` принимает AccountId/idempotency_key и готовое содержимое (email subject/text/optional html), не business type/variables. Destination/customer email/phone и provider не принимаются; verified contact/channel/sender/vendor выбирает Identity. Caller готовит текст и проверяет resource ownership; Identity — machine/audience/scopes/account/contact/channel policy без membership. First accepted request wins по caller/key: любое новое repeat body/accountId возвращает первый результат без сравнения. request_hash/JCS и отдельный source_message_id исключены. Business oneof и hash callback удалены K1.1; content передаётся oneof `content` по каналу (сейчас только `email`).

Целевой Worker готовит вызов provider по AccountId/ready content; не требуется отдельная persistent delivery history/JSON snapshot. Attempts0; failure/exception/timeout1…4 →ScheduledAt=server now+1мин, failure5 →safe log и немедленное удаление row/content/key; success →ProcessedAt и удалить ближайшим проходом cleanup после успеха. Нет delivery_unknown/reconciliation blocking или обязательной provider receipt/webhook ветки. При lost ACK/crash возможен дубль; существующие provider SDK capabilities не превращаются в exactly-once гарантию.

Все delivery addresses принадлежат только Identity; `ContactAdminService` показывает их только авторизованному Identity-разделу Backoffice. AccountReadService и продуктовые/почтовые replies адресов не содержат.

[Сверка целевых границ](docs/USER-DATA-CONTRACT-GAPS.md): Identity владеет общим Account/auth/security/contacts/mail. Каждый продукт владеет локальным Account с Id = IdentityAccountId, профилем, доступом, банами и domain permissions. Первый валидный OIDC callback идемпотентно создаёт локальный Account выбранного продукта без второй регистрации; общего membership/JIT API нет. Health consent/tokens принадлежат только Fit и не являются Identity Google login. Browser self API остаётся у backend владельца, не у общего admin transport.

`GetApplicationMembership` и `MembershipAdminService` удалены K1.1; `StaffAuthorizationService.GetAccessContext` (только допуск Identity, сессия и UV, без product permissions) добавлен там же.

## Роли сотрудников и claim

Роли сотрудников — массив строк `accounts.roles` Identity с фиксированным allowlist: `identity.owner`, `identity.admin`, `folio.admin`, `folio.viewer`, `fit.admin`, `fit.viewer`, `billing.admin`, `billing.viewer`. Читает `AccountAdminService.GetAccountRoles`, заменяет весь массив `ReplaceAccountRoles` — только `identity.owner`. Личность и роли оператора доходят до admin gRPC через token exchange (RFC 8693, решение владельца 2026-12-04): Backoffice.Server обменивает токен сотрудника на короткоживущий делегированный токен с audience конкретного admin-API (`sub` — AccountId оператора, `act` — Backoffice.Server, роли многозначным claim `role`, OpenIddict `Claims.Role`) и передаёт его в `authorization`; actor из полей запроса не принимается; каждый продукт сам сопоставляет роль с операциями (таблицы — в [CHANGELOG](CHANGELOG.md)). StaffGrant, grant_id, application_id и динамический CRUD ролей не существуют.

При удалении общего Account Identity надёжно публикует AccountDeleted; каждое приложение независимо применяет последствия по своей локальной policy. Fixed technical subscribers и per-consumer retry/ACK — доставка события, не per-account participant registry. Identity не хранит application_memberships/application_data_footprints, usage ledger или participant snapshot, не командует product delete, не опрашивает cleanup status и не определяет global completion. Status Identity подтверждает только собственное удаление и evidence публикации/доставки события; event ACK не означает завершение физической очистки продуктов. Folio самостоятельно сохраняет свою policy отзыва и удаления всех paid/unpaid licenses/keys/activations без восстановления; local Fit purge их не затрагивает. Немедленное глобальное стирание не обещается.

SelfDataExport исключён полностью: archive/download API, jobs, payloads, storage, templates и tests не входят в текущий или optional backlog; фотоэкспорт Folio не затронут. Копии БД обслуживает облако, application RPC/jobs создания, ротации и восстановления копий БД и правило пяти копий не создаются. Self security/recovery/delete/status формы группируются в существующем разделе «Безопасность» соответствующего владельца, без отдельного UI проекта.

## Wire правила

- AccountId — decimal string положительного bigint, не JSON/JavaScript number.
- UUID — lowercase canonical string. Время — protobuf Timestamp, business date — LocalDate.
- Pagination: page≥1, page_size0→25, max100; query≤200. Административный query с адресом не логируется и не помещается в browser URL.
- MutationContext: mutation_id, optional expected_revision, reason. Actor берётся из проверенного token/session, а не request.
- Продуктовые RPC имеют registered machine audience/scope; caller проверяет принадлежность своего получателя. Допуск оператора проверяет Backoffice.Server через `GetAccessContext`; каждый admin-сервис сам проверяет делегированный токен, audience, scope и роль. Локальные product permissions/доступ/баны остаются у владельца продукта. Свежесть чувствительных действий проверяется server-side.
- Status — стандартный gRPC status; safe ErrorDetail в binary trailer `elwark-error-bin`. UNAVAILABLE/DEADLINE_EXCEEDED не доказывает, что mutation не выполнена.
- Тип события — строка `<домен>.<событие>.v<N>` (`elwark.identity.account.deleted.v1`); сопоставление с oneof `AccountEvent` — в [CHANGELOG](CHANGELOG.md).
- Closed oneof вместо arbitrary JSON/Any. Unknown enum/field не превращается в успех неподдерживаемой операции. Нулевые enum values — UNSPECIFIED.
- Typed request/response каждой RPC; нет EF entities, provider secrets, raw payment/health payload.

Бизнес-лимиты и domain permissions описаны у соответствующего владельца продукта, Identity staff admission/security и transport deadlines — в профильных спецификациях. Private gRPC не заменяет browser HTTPS, OIDC endpoints и внешние provider webhooks.

Folio и Fit вызывают Identity и Billing, без прямой связи друг с другом; Billing вызывает продукты (`HandleBillingEvent`), Identity вызывает Billing (чеки). Backoffice.Server может вызывать их admin RPC; Identity.Worker — event API продуктов (`AccountEventsReceiverService`). Product cleanup status не опрашивается Identity. Внешние provider API остаются HTTPS. Наличие schema не открывает публичный gRPC для browser.

## Submodule

После публикации тега `vX.Y.Z` (задача K1.5):

```sh
git submodule add git@github.com:nmakhmutov/Elwark.Contracts.git contracts
git -C contracts checkout --detach vX.Y.Z
git submodule update --init --recursive
```

Gitlink фиксирует точный commit опубликованного тега `vX.Y.Z`; шаг принимается только на теге. Для прототипа до выпуска тега допустим локальный `../Elwark.Contracts`. Не использовать `update --remote` в build. Не копировать отдельные proto в проекты. Обновление pin — отдельный PR.

Каждый потребитель (все на .NET 11) генерирует код из `contracts/proto`; generated files не коммитятся. PR обновления pin обновляет gitlink; сборка и тесты потребителя проверяют код на их стендах; автоматическое обновление submodule не означает deployment.

Потребитель перечисляет нужные proto в `<Protobuf>` с `ProtoRoot=contracts/proto` и `GrpcServices=Server|Client|Both`. Общие сообщения генерируются в одной сборке адаптера. Backoffice.Client использует собственные HTTPS DTO, а private gRPC типы остаются в Backoffice.Server.

## Совместимость и выпуск

Package `.v1` — текущий собственный протокол; `VERSION` — SemVer набора. По политике владельца изменения вносятся непосредственно в v1, несовместимость допустима; параллельные версии и адаптеры только ради совместимости не требуются. Права, владение, TTL и значения по умолчанию проверяются семантически, производители и потребители согласуются.

CI (один job `.github/workflows/contracts.yml`) выполняет `buf format --diff --exit-code`, `buf lint` и `buf build`; `buf breaking` не включается автоматически по тегу и может вернуться только по явному решению владельца. Buf не проверяет permissions/TTL/семантику, поэтому они входят в review release notes. Release tags не перемещаются; branch protection и запрет force push настраивает владелец hosting. Наличие нового тега владелец сверяет вручную с pin потребителя.

## Проверка

Buf 1.75.0 (версия закреплена в workflow):

```sh
timeout 120 buf format --diff --exit-code
timeout 120 buf lint
timeout 120 buf build
```

Обновляйте каталог вручную в том же изменении, что и схемы. Сверяйте методы и поля с исходными схемами или дескриптором Buf.

Последнее уточнение очереди: Identity Payload — типизированный jsonb NOT NULL без прикладного шифрования. Успешный provider acceptance ставит ProcessedAt; обработанная строка не отправляется снова и удаляется существующим Worker cleanup ближайшим проходом без минимального часового хранения. После физического удаления GetMessageStatus возвращает NOT_FOUND, caller/key можно использовать заново; replay гарантирован только пока строка существует. Контракт не обещает часовой доступности успешного статуса. Pending без age TTL, failure1…4 с минутным retry/failure5 log+delete сохраняются. Отдельный verification-token store не нужен: после успешной отправки/удаления письма новый явный запрос подтверждения создаёт новую ссылку. Runtime-код здесь не меняется.

