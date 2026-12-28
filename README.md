# Elwark.Contracts

Shared internal gRPC schemas for Elwark services. Consumers generate code from
the pinned schemas in their own repositories; do not copy proto files or commit
generated code.

## AccountId

В Protobuf все идентификаторы аккаунтов используют [общее сообщение](proto/common/v1/types.proto)
`elwark.common.v1.AccountId`. Поле `value` содержит положительный номер аккаунта.

```proto
message AccountId {
  int64 value = 1;
}
```

В запросах, ответах и событиях тип поля — `elwark.common.v1.AccountId`, для списка —
`repeated elwark.common.v1.AccountId`. Скалярные `int64` и `string` вместо сообщения недопустимы.

## Public API tokens

Access tokens for a product's public HTTP API are issued by Identity and carry these agreed names.

| Client | Audience | Scope | Used for |
| --- | --- | --- | --- |
| `elwark.folio.desktop` | `folio-api` | `folio.device` | Device registration in Folio, `POST /client/v1/devices` |

Folio must check both the audience and the scope. Tokens are signed with ES384.

## Администрирование Folio

[Folio admin v1](proto/folio/admin/v1) обслуживает Backoffice и регистрацию опубликованных релизов.
На чтение нужен делегированный токен для `folio-admin` с `folio.admin.read` и ролью `folio.viewer`
или `folio.admin`. Для изменений нужны `folio.admin.write` и `folio.admin`. Автор операции — сотрудник
из `sub`. Только издатель `elwark.folio.publisher` вызывает `RegisterRelease` с машинным токеном
для `folio-releases` и правом `folio.releases.register`.

В [IssueGiftRequest](proto/folio/admin/v1/license_service.proto) передавайте `idempotency_key` —
непустой UUID в формате `D`. Создавайте ключ один раз на отправку формы и сохраняйте его при повторе.
Повтор с тем же автором и параметрами возвращает выданную лицензию. Повтор с изменёнными данными
завершается ошибкой `AlreadyExists`. Для второго подарка нужен новый ключ.

UUID в полях `bytes` передаются в сетевом порядке. В списках `page.limit` по умолчанию равен 25,
максимум 100. Для продолжения передайте `next_token` в `page.token` с исходными фильтрами.

## Billing

[Схемы Billing v1](proto/billing) описывают покупку, чеки, события, обслуживание и административные операции.
Для ручного возврата [`RefundOrderRequest`](proto/billing/admin/v1/operations_service.proto) передаёт
идентификатор заказа `order_id` в поле 1 и служебную причину `reason` в поле 2.
Строка обязательна для операции. Отсутствующее поле в proto3 читается как пустая строка.
Backoffice и Billing должны отклонять пустую строку, строку из одних пробелов, текст длиннее
200 символов, управляющие символы и `@`. Billing определяет сотрудника по делегированному токену.
Текст причины хранит только Billing в истории возврата. В журнал Backoffice и чеки он не входит.
В [`PurchaseReversed`](proto/billing/events/v1/billing_events_service.proto) поле `reason` по-прежнему
различает возврат и оспаривание платежа. Служебный текст в событие не входит.

### Разбор возвратов

В [`OperationsService`](proto/billing/admin/v1/operations_service.proto) для чтения нужны
`billing.admin.read` и роль `billing.viewer` или `billing.admin`.

- `ListRefundReviews` показывает расхождения сразу, остальные незавершённые попытки — с момента
  `requested_at + 24 часа`, независимо от расписания проверок. Сначала идут самые старые запросы,
  при одинаковом времени — по `order_id`. Для продолжения передайте `next_token` в `page.token`.
- `GetOrderResponse.pending_refund` возвращает текущую незавершённую попытку с момента запроса.
  По ней можно начать сверку до появления заказа в списке. После завершения поле отсутствует.
- Возраст считается от `requested_at`. В `attempt_status` различаются неизвестный исход и принятие
  заявки посредником. Принятие заявки ещё не означает выплату. В `check_status` передаётся состояние
  сверки, в `review_reason` — код расхождения. Если проверки ещё не было, `last_check_at` отсутствует.
  Если следующая проверка не назначена, `next_check_at` отсутствует.

Обе команды требуют делегированного токена для `billing-admin`, роли `billing.admin`, права
`billing.admin.write` и подтверждения passkey не старше двух минут. Передавайте `attempt` из ответа
Billing целиком. В него входят `order_id`, положительный номер попытки `sequence` и версия `updated_at`
с точностью до микросекунды. Billing проверяет их под блокировкой заказа. При смене попытки или
версии возвращает `Aborted`. После обращения к посреднику Billing повторно проверяет актуальность
попытки и право завершить сверку.

- `RequestRefundCheck` запрашивает состояние исходной попытки по правилам автоматической сверки.
  Команда не вызывает `RefundOrder` и не отправляет деньги.
- `ConfirmRefundResult` требует служебную причину `reason` по правилам ручного возврата и
  `provider_confirmation_id` — идентификатор подтверждения у посредника. От 1 до 256 символов ASCII,
  первый — латинская буква или цифра, далее допустимы ещё `_` и `-`. Ссылку в виде URL,
  ответ посредника и желаемый итог передавать нельзя. Billing сам проверяет подтверждение
  у посредника, сопоставляет заказ, попытку, платёж, полную сумму и валюту. Пока подтверждения
  нет или данные расходятся, разбор остаётся открытым. Причина хранится только в Billing.

Обе команды возвращают `google.protobuf.Empty`. Для проверки результата перечитайте `GetOrder`.
При потере ответа не повторяйте команду автоматически.

## Проверка схем

[CI](.github/workflows/contracts.yml) запускается при изменениях `proto/`, `VERSION` или самого workflow,
а также вручную. Он проверяет формат `VERSION` (`X.Y.Z` без префикса `v` и ведущих нулей)
и компилирует все схемы через `protoc`. Публикация релизов и создание тегов отключены.
Версия файла и версия протокола `v1` независимы.

## Release rules

A release tag never moves and is never reused. Every consumer pin update is a
separate PR; it runs the consumer's compile, unknown enum/oneof, deadline/error
and product tests. Schema PRs carry the schema diff.

## Add Contracts to a consumer

Start from a reviewed, committed integration (code generation, CI and build
configuration). Preserve unrelated work separately; the working tree and index
must be clean. Commit all needed reviewed source and configuration changes first
and rerun checks. Do not commit generated code. Use the existing PR branch workflow.

For Identity, the owner runs these commands after the tag has been published:

```sh
cd /Users/neil/git/Elwark.Identity
timeout 120 git submodule add git@github.com:nmakhmutov/Elwark.Contracts.git contracts
timeout 120 git -C contracts switch --detach v1.0.0
```

Replace `v1.0.0` with the published version. Verify the committed configuration generates
the required client and server code from `contracts/proto`. With Docker running
for integration tests, build and test before committing:

```sh
timeout 600 dotnet build Elwark.Identity.slnx
timeout 900 dotnet test Elwark.Identity.slnx
```

After checks pass, the owner pushes the pin from the consumer PR branch:

```sh
timeout 120 git add .gitmodules contracts
timeout 120 git commit -m "Pin Contracts v1.0.0"
timeout 120 git push
```

Open a PR, wait for CI and merge through the normal workflow. `.gitmodules`
stores the URL; the parent gitlink records the exact commit. A detached HEAD in
`contracts/` is expected; do not track a branch.

For a new checkout of a consumer, initialize its submodules when cloning:

```sh
timeout 120 git clone --recurse-submodules git@github.com:nmakhmutov/Elwark.Identity.git
```

For an existing checkout, run from its root:

```sh
timeout 120 git submodule sync --recursive
timeout 120 git submodule update --init --recursive
```

These commands restore the committed pin. Do not use `--remote` in builds or
checkout workflows.

## Update a consumer

After publication, start from the committed integration and clean tree and index
described above. On the existing consumer PR branch, run from its root:

```sh
timeout 120 git -C contracts fetch --tags origin
timeout 120 git -C contracts switch --detach vX.Y.Z
```

Replace `vX.Y.Z` with the new published tag. Update generated-code inputs and
consumer behavior as needed, then build and run the consumer's tests. If this update requires source or configuration changes, stage those reviewed
files explicitly alongside `contracts` before committing. After checks pass, the
owner commits and pushes the pin on that PR branch:

```sh
timeout 120 git add contracts
timeout 120 git commit -m "Update Contracts to vX.Y.Z"
timeout 120 git push
```

Open the separate PR, wait for CI and merge through the normal workflow.

CI потребителя собирает и тестирует код с закреплённым коммитом `contracts/`.
При обновлении проверьте соответствие указателя выбранному тегу и совместимость сервисов.
