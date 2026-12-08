# Contracts: выпуск и подключение к миграции Elwark

3 декабря 2026 года (обновлено 4 декабря). [Общий порядок](../../ELWARK-MIGRATION.md) (§2.4, §4.1, M01) — источник решений; при противоречии действует он. Документ дополняет [README](../README.md), [схемы](../proto/elwark) и [сверку границ](USER-DATA-CONTRACT-GAPS.md).

## Текущее состояние (4 декабря 2026)

- Срез M00 содержал 27 proto и 94 RPC. Серверный срез K1.1 содержит 21 proto и 62 RPC. С локальными подготовительными схемами Billing каталог включает 25 proto и 80 RPC.
- `VERSION` остаётся `1.0.0`. Серверный срез прошёл GitHub CI на `06006c31…`. CI на согласованном commit выпуска с локальными схемами и правками, тег и gitlinks потребителей ожидаются. [Чек-лист выпуска](#k15-тег-и-выпуск).
- AccountRead выдаёт текущее состояние. `AccountSummary` и `AccountDeliveryState` не содержат `revision`. [M03, задача 5](../../Elwark.Identity/docs/superpowers/plans/2026-12-04-m03-identity-local-oidc.md).

<a id="k0-инвентарь-и-семантика-m00--partial"></a>

## K0. Инвентарь и семантика (M00)

Только документы и таблицы. Срез и доказательства в [карте потребителей](implementation/consumer-inventory.md),
[семантике полей](implementation/rpc-semantics.md) и [реестре O0](implementation/environment-inventory.md).

- [x] Сопоставлены действующие операции и 94 RPC из 27 proto с утверждёнными целями или основаниями
  исключения. Привязки ведут к Folio, ControlPanel, Identity, Fit и [локальной карте Billing](../../Elwark.Billing/docs/implementation/consumer-inventory.md#target).
- [x] Для 751 поля зафиксированы типы, presence, defaults, enum и oneof, известные ограничения и
  допустимые получатели. Контактные адреса доступны только через Identity ContactAdmin в авторизованном
  разделе Identity в Backoffice. Точные правила целевого формата, ещё не заданные пределы, поля ответа,
  области доступа и аудитории закрепляются на K1.1/K1.4.
- [x] Сопоставить уведомление Folio об изменении лицензии с готовыми subject/text/optional html и source outbox.
  [Связь с исходным поведением и F2](implementation/consumer-inventory.md#folio-уведомление-об-изменении-лицензии).
- [x] Зафиксировать границы общего входа, владения контактами и health данными, приватного native gRPC,
  публичного HTTPS и `AccountDeleted` с проверяемым ACK. [Целевые границы](implementation/consumer-inventory.md#границы-цели).

**Выход K0 принят для M00.** У исходных действий установлены владельцы, согласованные цели или основания
исключения. Цель может быть операцией внутри своего сервиса или браузерным сценарием без shared RPC.
Точные схемы, Buf, CI, выпуск и pin проверяются в M01. Проверки взаимодействия сервисов выполняют потребители.

## K1. Первый выпуск (M01)

### K1.1. Правки схем по §4.1 общего файла

**Файлы:** `proto/elwark/**`, `CHANGELOG.md`.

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
- [x] AccountAdmin: чтение и замена `roles` (string[]); allowlist в `accounts.roles`: `identity.owner`, `identity.admin`, `folio.admin`, `folio.viewer`, `fit.admin`, `fit.viewer`, `billing.admin`, `billing.viewer`; claim ролей в токене.
- [x] `StaffAuthorizationService.GetAccessContext` (только Identity admission/session/UV, без product permissions).
- [x] Формат типа события `<домен>.<событие>.v<N>`, например `elwark.identity.account.deleted.v1`. Решение владельца 2026-12-07: добавлено событие разблокировки `elwark.identity.account.enabled.v1` (парное к `elwark.identity.account.disabled.v1`), `AccountEvent.enabled` (номер 7 после перенумерации 2026-12-08); публикуется атомарно при ручной разблокировке сотрудником, подписчик вправе игнорировать, идемпотентность по `event_id`, порядок по `updated_at` (`UpdatedAt` аккаунта).
- [x] `elwark.folio.admin.v1` под задачу 07 Folio (лицензии, подарки, релизы, feature flags, overview); админ-API Folio сразу gRPC. `product_account_service.proto` сверен на K1.1 с границей Identity и удалён (аккаунты и роли — Identity, лицензии аккаунта — фильтр `ListLicenses`; локальный бан продукта в список задачи 07 не входит).
- [x] Подготовлены локальные схемы Billing по K1.4. Приёмка и выпуск ожидаются.

**Приёмка K1.1:**

- [x] Каждая правка имеет semantic notes в `CHANGELOG.md`: лимиты, permission mapping (audience, scope и роль для каждого RPC), ошибки, deadlines.
- [x] Серверный `docs/RPC.md` обновлён вручную для 62 RPC. Текущий локальный каталог сверён с дескриптором, включая K1.4 и изменения Identity.
- [x] Два независимых ревью; решения сверх документов приняты владельцем 2026-12-04 (CHANGELOG, «Решения владельца»).
- [x] Локальные `buf format --diff --exit-code`, `buf lint` и `buf build` прошли. Проверка breaking не является действующим требованием по политике v1.

Техническая приёмка K1.1 закрыта. Правки I3/I7 по удалению полей `revision` и `blocked_until`, а также решение владельца от 8 декабря 2026 года (ревизии не нужны: свежесть и порядок определяет `updated_at` сущности; поля-предусловия `MutationContext.revision` и `connection_revision` типа `Timestamp`, поля сущностей и ответов `updated_at`, `account_revision` удалено, `AccountEvent.occurred_at` → `updated_at`, `MutationReceipt.completed_at` удалено; версия 1.0.3). `revision` — метка времени `updated_at`, которую клиент видел при чтении; счётчика нет; несовпадение → ABORTED. и подготовленные схемы K1.4 входят в сверенный локальный каталог. I4 и I7 также зависят от выпуска и предыдущих шагов Identity.

### K1.2. Минимальная проверка схем: buf.yaml и CI format/lint/build

- [x] `buf.yaml` использует lint STANDARD и breaking FILE. Текущий workflow запускает Buf 1.75.0, форматирование, lint и build. Breaking не включается автоматически по тегу; возвращение требует явного решения владельца.
- [x] Buf 1.75.0 прошёл format, lint и build в локальной копии с актуальными схемами. Job `schemas` на серверном срезе прошёл Format и Lint. Шаг Breaking завершился по ветке первого выпуска, поскольку `v*` ещё нет. Согласованный commit выпуска проверяется в K1.3. [GitHub Actions](https://github.com/nmakhmutov/Elwark.Contracts/actions/runs/47317381781/job/144987770912).

### K1.3. Реальный запуск CI на GitHub

- [x] Проверен успешный реальный запуск GitHub Actions для серверного `06006c31b9f153c3c15338e03c48271a8b293f03`. [GitHub Actions](https://github.com/nmakhmutov/Elwark.Contracts/actions/runs/47317381781).
- [ ] Job `schemas` зелёный на согласованном commit выпуска, включая изменения схем рабочего дерева и Billing по графику выпусков.

### K1.4. Proto Billing

Из [плана Billing](../../Elwark.Billing/docs/PLAN.md), раздел «Контракты». Входят в выпуск M01 либо в следующий выпуск, но до задачи L1 Billing.

| Файл | Сервис | Реализует | Вызывает |
| --- | --- | --- | --- |
| `proto/elwark/billing/v1/checkout_service.proto` | `elwark.billing.v1.CheckoutService`: `ListOffers`, `CreateCheckout`, `GetCheckout` (позже `CancelSubscription`) | Billing | Folio, Fit |
| `proto/elwark/billing/v1/receipts_service.proto` | `elwark.billing.v1.ReceiptsService`: `ListReceipts`, `GetReceipt` | Billing | Identity («Покупки») |
| `proto/elwark/billing/events/v1/billing_events_service.proto` | `elwark.billing.events.v1.BillingEventsService`: `HandleBillingEvent` (`PurchaseCompleted`, `PurchaseReversed`) | каждый продукт | Billing |
| `proto/elwark/billing/admin/v1/operations_service.proto` | `elwark.billing.admin.v1.OperationsService`: предложения, цены, провайдеры, заказы, ручной возврат | Billing | Backoffice |

- [x] Общие типы (AccountId, ошибки, MutationContext) берутся из `elwark.common.v1`. Роли `billing.admin`/`billing.viewer` и permission mapping — по K1.1.
- [x] Четыре proto и 18 Billing RPC проверены Buf и отражены в `docs/RPC.md`. [Семантика Billing](../CHANGELOG.md#k14--billing).
- [ ] Review владельца для текущего набора K1.4 после решений L0 и включение в согласованный выпуск до L1.

### K1.5. Тег и выпуск

- [ ] Review и merge правок K1.1–K1.4, включая решения L0 и review Billing. Изменение `VERSION` в согласованном commit `master` выражает намерение владельца выпустить версию; проверка схем должна пройти на этом commit.
- [ ] После успешного CI workflow создаёт аннотированный тег `vX.Y.Z` на точном SHA и GitHub Release. Повторный запуск восстанавливает отсутствующий release при совпадении SHA; существующий тег на другом SHA вызывает ошибку. Теги не перемещаются и не переиспользуются; владелец защищает их на хостинге.

**Первый выпуск.** Установка workflow сама по себе не выпускает текущий `1.0.0`: после установки требуется изменение `VERSION` в `master`. Владелец проверяет выпуск, полный SHA и CI, затем здесь фиксируются тег, SHA, ссылка на CI и состояние gitlink каждого потребителя. Только job публикации получает `contents: write`; события от `GITHUB_TOKEN` не запускают downstream workflow. Автоматизация обновления потребителей потребует отдельной интеграции и credentials.

## K2. Подключение потребителей (M01, затем по этапам)

| Consumer | Генерация и граница | Этап gate |
| --- | --- | --- |
| Identity.Api | servers AccountRead, Messaging, StaffAuthorization, Admin; clients Billing | M03 |
| Identity.Worker | clients AccountEvents подписчиков | M04–M05 |
| Backoffice.Server | clients Identity, Folio, Fit, Billing admin | M07 |
| Folio server (.NET 11) | `Grpc.AspNetCore`, `Grpc.Net.Client`, `Grpc.Tools`, servers Folio admin и `HandleBillingEvent`, clients Identity и Billing | M06/M08 |
| Fit backend | clients Identity и Billing, servers Fit admin и `HandleBillingEvent` | M09 |
| Billing | servers Checkout, Receipts, Admin; clients `HandleBillingEvent` | M09B |

- [ ] Для каждого consumer агент готовит содержимое `.gitmodules` и точные команды `git submodule add <url> contracts` с последующим `git -C contracts checkout vX.Y.Z` и `git add .gitmodules contracts` и **останавливается**; команды выполняет владелец. Далее agent настраивает read-only доступ в CI и recursive checkout. Потребители используют net11.0 и образы .NET 11. Identity использует совместимый SDK, остальные серверы закрепляют SDK 11.0.100.
- [ ] Код генерируется при сборке из `contracts/proto` (.NET Grpc.Tools) со своими NuGet locks; ручные копии proto удаляются после переключения handlers.
- [ ] Build падает при отсутствующем, грязном или несовпавшем gitlink; `git submodule update --remote` в build запрещён. Обновление pin — отдельный PR.
- [ ] Для прототипа до выпуска тега допустим локальный путь `../Elwark.Contracts`, но задача принимается только на теге.
- [ ] Новый тег владелец сверяет с pin каждого потребителя.

**Выход M01:** тег, submodule у существующих потребителей. Для отсутствующих host фиксируется pending integration; реальный сервер проверяется в своём репозитории, сборка не заменяет runtime acceptance.

## K3. Контроль следующих выпусков (M01 и далее)

Правило: изменение схемы → review владельца → release (тег) → PR обновления pin у потребителей.

- [ ] Каждый PR схем содержит schema diff, semantic changelog; семантическая проверка прав, значений и согласованности производителей с потребителями.
- [ ] Изменения вносятся в текущий v1; обновление производителей и потребителей согласуется без обязательной параллельной поддержки старых форм.
- [ ] PR обновления pin проверяет compile, unknown enum/oneof, deadlines/errors и тесты продукта.
- [ ] Тег не перемещается. Безопасность развёртывания и обработка недоступных вызовов проверяются в M10 без требования поддерживать прежние формы схем.

При проверке M10 сверяются опубликованная версия, gitlink и поддерживаемые методы каждого развёрнутого сервиса. Версию и commit можно сверить в безопасных диагностических метаданных окружения.

## Уточнение документации

По прямому указанию владельца операционный README ведётся на английском языке. Подтверждён процесс закрепления потребителей на опубликованных тегах: каждый gitlink указывает на конкретный commit версии, обновление выполняется отдельным PR. Это уточнение не закрывает задачи K и не означает выпуск тега.

## Решение владельца от 2026-12-04: нумерация proto

По указанию владельца из всех схем удалены объявления `reserved`. Поля сообщений перенумерованы последовательно с 1 по порядку объявления, включая `oneof`; значения enum проверены на последовательность с 0 и `UNSPECIFIED` на нуле. Изменение несовместимо на wire; производители и потребители должны перейти на согласованный выпуск совместно.

Проверки: скрипт последовательности полей и enum и отсутствия `reserved` прошёл; `git diff --check` прошёл. Buf 1.75.0 отсутствует в доступном окружении, поэтому `buf format --diff --exit-code`, `buf lint` и `buf build` не выполнены и требуют повторного запуска.
