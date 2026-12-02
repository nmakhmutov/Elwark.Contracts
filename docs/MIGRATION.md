# Contracts: выпуск и подключение к миграции Elwark

30 ноября 2026 года. Только план дальнейших действий. [Общий порядок](../../ELWARK-MIGRATION.md): M00–M01, затем version updates во всех этапах. Этот документ дополняет [README](../README.md), [RPC inventory](RPC.md) и [distribution spec](../../Elwark.Identity/docs/superpowers/specs/2026-11-29-protobuf-contracts-distribution.md).

Локальные K0–K3 не совпадают с этапами C1–C5 distribution spec: K0 — semantic/source coverage, K1 — release, K2 — consumer integration, K3 — subsequent releases. K2 делится на bootstrap M01 и реальную компиляцию отсутствующих пока host на этапах M03/M04/M07/M09.

## Текущий результат

27 proto/94 RPC и tooling созданы в неопубликованном рабочем diff. Runtime Notification удалён, история сохранена. Имеющееся legacy compile/smoke evidence относится к net10.0/SDK10.0.201 и Rust, не доказывает целевую .NET11 совместимость или наличие implementations servers. До commit/push новых schemas ни один потребитель не может закрепить их gitlink. VERSION1.0.0 пока не опубликованный release. Текущая сессия меняет только Markdown: `.proto`, generated RPC.md, codegen/toolchain/config/CI и tests не меняются и не перезапускаются как результат этой правки.

[Сверка целевых границ](USER-DATA-CONTRACT-GAPS.md) обязательна до freeze затронутых flows. Существующие GetApplicationMembership/MembershipAdminService и связанные поля не соответствуют новой product-local модели и будут удалены или скорректированы отдельной проверенной правкой schemas. Membership-change event, product lifecycle-status RPC и aggregate admin deletion polling исключены из backlog. GetAccessContext запланирован как будущее Identity-only admission/session/UV дополнение без product permissions; review/release обязательны до freeze зависящих B1/B2/I7 flows. Для существующего Folio local grant-change notification обязателен отдельный parity mapping/review в K0 и до freeze B6; текущий typed oneof не подтверждает его покрытие. Event ACK подтверждает durable применение/доставку, не physical purge; Identity не ожидает global completion.

Последнее уточнение очереди: Identity Payload — типизированный jsonb NOT NULL без прикладного шифрования. Успешный provider acceptance ставит ProcessedAt; обработанная строка не отправляется снова и удаляется существующим Worker cleanup ближайшим проходом без минимального часового хранения. После физического удаления GetMessageStatus возвращает NOT_FOUND, caller/key можно использовать заново; replay гарантирован только пока строка существует. Контракт не обещает часовой доступности успешного статуса. Pending без age TTL, failure1…4 с минутным retry/failure5 log+delete сохраняются. Отдельный verification-token store не нужен: после успешной отправки/удаления письма новый явный запрос подтверждения создаёт новую ссылку. Текущие proto/generated catalog и runtime-код здесь не меняются.

## K0. Сверить семантику первого выпуска

Отмена сообщений исключена владельцем. В будущей проверенной правке schemas удалить/пересмотреть MessagingService.CancelMessage, MessageAdminService.CancelMessageRequest, связанные request/response и MESSAGE_STATUS_CANCELLED; не реализовывать cancel handlers/state/UI. EnqueueMessage/GetMessageStatus сохраняются, Status в таблице отсутствует, ответ вычисляется по ProcessedAt. Transport deadlines/CancellationToken и business authorization guards не являются отменой сохранённого задания и сохраняются. Текущие 27 proto/94 RPC/generated RPC.md здесь не меняются; после schema correction выполнить совместимость, codegen/catalog, review/release/pin.

Простая mail retry policy вместо истории/сверки: Attempts integer0, failure1…4 →server now+1мин в том же ScheduledAt, failure5 →safe error log/delete row/key сразу, success →ProcessedAt и ближайший cleanup без часового ожидания. Никаких message_attempts/DeliveryState/NextAttemptAt/per-message lease/frozen-state/reconciliation stores. Timeout/Unknown также failure, допускаются дубли при lost provider ACK/crash. Пересмотреть RequestMessageReconciliation/статусы прежней схемы и запретить ручным RPC обход5 failures/восстановление удалённого messageId; current27proto/94RPC исправляются отдельным review/release/pin, не этой документацией.

В новом ready-content контракте согласовать и выпустить scheduled_at (обязательный Timestamp с presence, абсолютное UTC «не раньше»). Для нового ключа дата обязательна; scheduled_at <= now — доступно сразу, будущее ожидает в общей очереди; replay первого caller/key игнорирует другую дату. Это отдельное значение от исключённого message expiry (NextAttemptAt не добавляется: ScheduledAt обновляет Worker при retry). Проверить roundtrip presence/UTC, boundary/not-before/restart и cleanup после успеха без часового ожидания только после provider acceptance; отдельного scheduler service не требуется. Текущие proto/field numbers/generated catalog не меняются документацией.

Согласованный lifecycle Messaging: message expires_at/deadline/TTL отсутствует, до отправки хранится; ProcessedAt ставится по положительному provider acceptance почты/SMS/другого канала. Ближайшим проходом cleanup после успеха удалить всю запись/content/key, без tombstone; ключ можно использовать заново. Ошибки/unknown не разрешают success cleanup, provider retry window не является TTL очереди. Пересмотреть expires_at ответа и MessageStatus.expired текущего draft вместе с content/channel wire. При lost Enqueue ACK и позднем retry после purge допускается повторная доставка — вечной dedupe нет. Code/proto/generated catalog в документационной сессии не менять.

Решение владельца по audit: административная история принадлежит Backoffice и его БД; Identity не хранит audit_events и не предоставляет audit API. До I7/B3 freeze удалить/пересмотреть текущие ListAuditEvents/AuditEventSummary IdentityOperationsService и identity.audit.read отдельным schema/catalog review/release. RPC reason/decisionId служат безопасной корреляцией журнала Backoffice, не требуют audit persistence в Identity. Поля/retention собственного Backoffice audit ещё не утверждены; текущие proto/generated catalog не меняются документационной правкой.

Решение владельца по ролям: Account.Roles string[] → accounts.roles text[], фиксированный allowlist в коде и управление массивом в карточке аккаунта Backoffice. Отдельные staff_grants/StaffGrant, grant_id/application_id assignments и динамический role/permission CRUD исключены. До I7/B3 freeze пересмотреть StaffAdminService.ListGrants/GrantRole/RevokeGrant/GetEffectivePermissions и StaffGrantChanged, определить защищённый AccountAdmin account-role read/update и выпустить проверенный release/pin. Текущие proto/generated catalog и число 27/94 этим документом не изменяются; новый roles event без consumer requirement не добавляется.

Решение владельца об управлении входами: только общий отзыв через Account.SecurityStamp и OpenIddict user authorizations/tokens, без собственной sessions table/store, списка устройств и выборочного отзыва. До freeze I7/B3 отдельно пересмотреть и удалить из target ListSessions/RevokeSession/SessionSummary, сохранить RevokeAccountSessions и passkey operations; schema/catalog correction → review/release → consumer pin. staffSessionId/sid остаётся protocol correlation, без требования к новой sessions persistence. В этой документационной сессии текущие 27 proto/94 RPC и generated catalog не изменяются.

**Файлы:** proto/elwark, docs/RPC.md, README.md, CHANGELOG.md; сопоставление с Folio parity ведёт Backoffice B0.

- [ ] Проверить полный RPC coverage существующих Folio admin actions, Identity account/contact/staff и fit operations. Не переносить arbitrary JSON/raw provider DTO.
- [ ] Зафиксировать ограничения, enum/oneof/optional defaults и safe field lists; адреса доступны только Identity ContactAdmin, отсутствуют в product replies.
- [ ] До I4/I8/B6 freeze исправить MessagingService/CheckDelivery по готовому content + AccountId/idempotency_key. Caller готовит текст у себя; Identity — contact/channel/sender/provider. First accepted wins без сравнения repeat body, убрать request_hash/JCS/source_message_id/business type/oneof и payloadHash/emailType callback. Сопоставить Folio grant-change notification с ready content/outbox/local ownership, не добавлять business message type. Новый wire content/channel ещё согласуется; текущие proto не изменены документацией.
- [ ] До freeze B1/B2/I7 проверить и выпустить запланированный GetAccessContext: только Identity admission/session/UV context, без product permissions; в текущих schemas метода ещё нет.
- [ ] Проверить first accepted wins для любого repeat body/accountId/channel после machine/caller/key auth до новой content validation; concurrent inserts возвращают победителя. Source intent/callback идентифицируется исходным key+AccountId; message TTL/expires_at отсутствует; ProcessedAt — положительный ответ провайдера, до этого запись хранится. Ближайшим проходом cleanup после успеха удалить запись/content/key, повторное использование ключа после удаления разрешено без tombstone. Lost Enqueue ACK + поздний retry после purge может повторить доставку. JCS/golden request hash fixtures не создавать; проверить5 неудач/минутный retry/log+delete на пятой; никакого обязательного frozen-state/reconciliation workflow.
- [ ] Зафиксировать auth boundary: primary Google/Microsoft, passkey дополнительный; bound-provider proof + предлагаемый TOTP/single-use code дают recovery-only session до нового passkey с UV, без обычного app/staff access или auto-grants. Email/password/magic-link login и public ResetMfa RPC не добавляются; контакты принадлежат только Identity, health consent/tokens только fit.
- [ ] Проверить топологию: Folio/fit вызывают только Identity из внутренних сервисов; Backoffice может вызывать их admin RPC, Identity.Worker — product delivery callbacks/events; product cleanup status не опрашивается Identity. Всё внутреннее — native gRPC/TLS; browser BFF/OIDC/external callbacks/API остаются HTTPS.
- [ ] Product boundary: Identity — только общий Account/auth/security/contacts/mail; локальный Account.Id = IdentityAccountId, профиль, доступ, баны и product permissions принадлежат приложению. Первый валидный OIDC callback создаёт локальный Account идемпотентно, без второй регистрации, центральных application_memberships/application_data_footprints и membership/JIT API. Проверить устаревшие GetApplicationMembership/MembershipAdminService draft отдельно до release.
- [ ] AccountDeleted: durable публикация Identity, fixed technical subscribers и независимая обработка каждым приложением с собственными inbox/tombstone/generation/cleanup policy. Не добавлять product delete command, status polling, participant snapshot, usage ledger или глобальный completion. Identity status отражает только своё удаление/event evidence; ACK не доказывает physical purge. Folio сам сохраняет policy revoke+purge всех paid/unpaid licenses/keys/activations; fit этим не управляет. SelfDataExport и функции приложения для создания, ротации и восстановления копий БД исключены из schemas и optional backlog; копии БД обслуживает облако.
- [ ] Messaging: product caller готовит свои subject/text/optional html и проверяет ownership/current domain state. Identity проверяет machine/audience/scopes/channel/account/contact и sender/vendor policy, без type/templates/membership. Backoffice вызывает product admin напрямую; product permissions остаются у владельца, Identity staff admission отдельно. CheckDelivery не сравнивает payload hash, использует исходный key+AccountId и сохранённый local intent.

**Выход:** source mapping не имеет непомеченных gaps; поля/tags первого выпуска пригодны всем consumers.

## K1. Выпустить первый неизменяемый baseline

- [ ] До release перевести tests/smoke/dotnet на net11.0, toolchain.lock.json/CI на SDK11.0.100, обновить/проверить package locks и выполнить весь .NET11↔Rust smoke. Сейчас исходники ещё закреплены на10; прежний успешный smoke не подтверждает net11.0.

**Файлы будущих изменений:** .github/workflows/contracts.yml, VERSION, CHANGELOG.md; hosting settings вне репозитория.

- [ ] Выполнить format/lint/build, compiled catalog freshness, negative breaking test, locked .NET/Rust smoke.
- [ ] Проверить CI на GitHub. Подготовленная конфигурация workflow не означает успешный реальный запуск.
- [ ] Добавить release descriptor/source archive/checksum manifest и validation tag=VERSION; текущий workflow сохраняет только descriptor artifact, это ещё не release pipeline.
- [ ] Опубликовать проверенный commit и tag, ограничить изменение опубликованных tags/branch bypass. Сначала выполнить применимые правила review/commit репозитория.
- [ ] Сохранить previous release commit/descriptor для следующего breaking check. Bootstrap допустим только для первой конверсии Notification, неизвестная revision всегда ошибка.

**Проверки:** `python3 tools/verify.py --buf /path/to/buf --against <baseline-commit> --smoke`; для первой конверсии явно `--allow-bootstrap`. `BUF=/path/to/buf python3 -m unittest discover -s tests -p 'test_*.py' -v`. Проверки должны реально использовать закреплённую Buf version, а не silently skip integration test в CI.

## K2. Подключить потребителей: bootstrap и поэтапная интеграция

| Consumer | Генерация и boundary | Gate |
| --- | --- | --- |
| Identity.Api | AccountRead/Messaging/StaffAuthorization/Admin servers | Local commands вместо generated domain entities |
| Identity.Worker | CheckDelivery/AccountEvents clients | Fixed configured targets, deadline/cancellation |
| Backoffice.Server | Identity/Folio/fit admin clients | Ни generated private transport, ни tokens не попадают в WASM |
| Folio server | Rust contracts crate + Tonic adapters | Совместимость с текущим Axum host; licensing HTTPS не меняется |
| fit backend | Identity clients и Operations/callback/event servers | Отдельный browser API, нет health values в admin schemas |

- [ ] Каждый consumer добавляет contracts/ submodule на released exact commit, read-only CI access и recursive checkout. Все .NET adapters/hosts/libraries/tests/CI, включая Identity, Backoffice и новый fit, используют net11.0, SDK11.0.100 и runtime/images11; текущие pins10 — legacy для будущего обновления, Rust Folio server не переводится на .NET.
- [ ] Генерация идёт из contracts/proto с собственными pinned NuGet/Cargo locks; повторно определённые private proto копии удаляются после переключения handlers.
- [ ] Build явно падает при отсутствующем/грязном/mismatched gitlink. Никакого fetch latest в build.
- [ ] Включить Dependabot update PR по examples/consumer-dependabot.yml и/или release checker tools/check_updates.py; разрешить private repo access. Exit2 — есть обновление, это не команда обновить production.

**Выход M01:** pin/submodule/private checkout и codegen foundation готовы для существующих проектов; для ещё отсутствующих host фиксируется pending integration, без их создания в Contracts task. **Поэтапный gate:** Identity.Api — M03; Identity.Worker — M04; Folio server — M06/M08; Backoffice.Server — M07; fit backend — M09. Каждый реально созданный consumer затем обязан собираться с закреплёнными schemas; общий consumer manifest закрывается в M10 для выбранного объёма. Реальный сервер проверяется в его репозитории, compile smoke не заменяет runtime acceptance.

## K3. Контроль следующих обновлений

- [ ] Добавить compatibility/consumers.yaml: repository, contract commit/version, supported packages/methods, minimum server release и ссылки на evidence. Сейчас файла нет; это release manifest для координации, не service discovery.
- [ ] Каждый change PR содержит descriptor/API diff и semantic changelog. Buf FILE против base revision плюс release comparison; запрет reuse tags/enum values.
- [ ] Additive rollout: schema release → server support → client update → canary. Несовместимые изменения — новый package major с переходным периодом; SemVer repo не отменяет wire compatibility.
- [ ] Consumer update PR проверяет compile, unknown enums/oneof absence, deadlines/errors, product ownership/local permission semantics, отдельный Identity staff admission и product-specific tests.
- [ ] Не перемещать старый release tag для исправления. Не откатывать clients на контракты, не поддерживаемые текущим server; выбрать совместимую пару из manifest.

**Evidence:** будущий docs/implementation/releases.md с release commit, descriptor checksum, CI run, consumer pins и tests. В план не записывать токены private Git/registry.
