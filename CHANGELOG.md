# Журнал изменений Contracts

Записи описывают семантику изменений схем: пределы, отображение прав, сроки и ошибки. Поля и номера — в [proto](proto/elwark).
Политика v1: изменения вносятся в текущий `.v1` на месте, совместимость со старыми версиями не требуется.

## 1.0.7 — 15 декабря 2026 — Folio maintenance

Добавлен `elwark.folio.maintenance.v1.FolioMaintenanceService` с тремя операциями обслуживания: `RunCleanup`, `RunOutboxRetention` и `CleanupReleaseArtifacts`. Worker планирует задания одним Quartz scheduler с RAM store
без доступа к БД и вызывает API продукта на внутреннем gRPC-порту. API отвечает за исполнение. Строки захватываются
через `FOR UPDATE SKIP LOCKED`, поэтому несколько реплик API безопасны.

### Методы, права и сроки

Новое значение audience — `folio-maintenance`, отдельный клиент — `elwark.folio.worker`.
Проверяются audience, срок токена, единственные `client_id` и subject с одинаковым значением, grant `client_credentials`,
согласованные presenters и scope `folio.maintenance`. Токены восстановления, staff, делегированного пользователя
и других клиентов не допускаются, даже если им ошибочно выдан scope обслуживания.

| Методы | Scope | Deadline клиента | Timeout API |
|---|---|---|---|
| `RunCleanup`, `RunOutboxRetention`, `CleanupReleaseArtifacts` | `folio.maintenance` | 2 минуты | 2 минуты |

Каждый метод возвращает неотрицательный `int64 deleted_count`: число удалённых строк (`RunCleanup`, `RunOutboxRetention`) или объектов хранилища релизов (`CleanupReleaseArtifacts`).
Все запросы пусты. Клиент не задаёт размер пакета, временные границы и срок хранения. Все временные границы
вычисляет API по внедрённым часам. Пустой успех, повтор очистки и нулевой счётчик нормальны.

### Ошибки

| Условие | gRPC status или результат |
|---|---|
| Токен отсутствует, истёк, malformed или audience неверна | `UNAUTHENTICATED` |
| Валидный токен, неверный grant/client/presenter или нет scope | `PERMISSION_DENIED` |
| Нет работы или просроченных строк, повтор очистки | `OK` и нулевой счётчик |
| Отмена клиента / истёк deadline | `CANCELLED` / `DEADLINE_EXCEEDED`, сохранённая работа остаётся в БД |
| Временная недоступность БД, хранилища или API | `UNAVAILABLE` |
| Неожиданная ошибка реализации | `INTERNAL`, безопасное сообщение без исключения и содержимого данных |

Ошибки передаются как gRPC status с `ErrorDetail`, код в `SCREAMING_SNAKE`.

## 1.0.7 — 15 декабря 2026 — Fit maintenance

Добавлен `elwark.fit.maintenance.v1.FitMaintenanceService` с одной операцией обслуживания `RunRetentionCleanup`. Worker планирует задания одним Quartz scheduler с RAM store
без доступа к БД и вызывает API продукта на внутреннем gRPC-порту. API отвечает за исполнение. Строки захватываются
через `FOR UPDATE SKIP LOCKED`, поэтому несколько реплик API безопасны.

### Методы, права и сроки

Новое значение audience — `fit-maintenance`, отдельный клиент — `elwark.fit.worker`.
Проверяются audience, срок токена, единственные `client_id` и subject с одинаковым значением, grant `client_credentials`,
согласованные presenters и scope `fit.maintenance`. Токены восстановления, staff, делегированного пользователя
и других клиентов не допускаются, даже если им ошибочно выдан scope обслуживания.

| Методы | Scope | Deadline клиента | Timeout API |
|---|---|---|---|
| `RunRetentionCleanup` | `fit.maintenance` | 2 минуты | 2 минуты |

`RunRetentionCleanup` возвращает неотрицательный `int64 deleted_count` — число удалённых строк за пределом окна хранения.
Все запросы пусты. Клиент не задаёт размер пакета, временные границы и срок хранения. Все временные границы
вычисляет API по внедрённым часам. Пустой успех, повтор очистки и нулевой счётчик нормальны.

### Ошибки

| Условие | gRPC status или результат |
|---|---|
| Токен отсутствует, истёк, malformed или audience неверна | `UNAUTHENTICATED` |
| Валидный токен, неверный grant/client/presenter или нет scope | `PERMISSION_DENIED` |
| Нет работы или просроченных строк, повтор очистки | `OK` и нулевой счётчик |
| Отмена клиента / истёк deadline | `CANCELLED` / `DEADLINE_EXCEEDED`, сохранённая работа остаётся в БД |
| Временная недоступность БД, хранилища или API | `UNAVAILABLE` |
| Неожиданная ошибка реализации | `INTERNAL`, безопасное сообщение без исключения и содержимого данных |

Ошибки передаются как gRPC status с `ErrorDetail`, код в `SCREAMING_SNAKE`.

## 1.0.6 — 12 декабря 2026 — стандартные пустые сообщения

Все оставшиеся пустые сообщения заменены на `google.protobuf.Empty`. Это входы `IdentityOperationsService.ListWorkers`,
`IdentityOperationsService.GetMessageQueueOverview`, `StaffAuthorizationService.GetAccessContext`,
`elwark.fit.admin.v1.OperationsService.ListProviders` и варианты событий аккаунта `disabled`, `enabled`, `deleted`.
Имена и номера полей событий, методы, права, сроки и ошибки сохранены. Содержимое сообщений при передаче не меняется.
Сгенерированные клиенты и серверы должны использовать стандартный тип вместо удалённых именованных сообщений.

## 1.0.5 — 11 декабря 2026 — Identity maintenance

Добавлен `elwark.identity.maintenance.v1.IdentityMaintenanceService` с десятью операциями обслуживания
и отдельным `ReportHeartbeat`. Worker планирует задания одним Quartz scheduler с RAM store без доступа к БД.
API отвечает за исполнение, доставку, повторы, очистку, ограничение частоты и присутствие Worker.
Сохранённые в БД права на обработку строк защищают от одновременного исполнения несколькими репликами API.

### Методы, права и сроки

Новое значение audience — `identity-maintenance`, отдельный клиент — `elwark.identity.worker`.
Доступ ограничен настроенным списком Worker-клиентов. Проверяются audience, срок токена, единственные `client_id`
и subject с одинаковым значением, grant `client_credentials`, согласованные presenters и требуемый scope.
Токены восстановления, staff, делегированного пользователя и продуктовых клиентов не допускаются,
даже если продукту ошибочно выдан scope обслуживания.

| Методы | Scope | Deadline клиента | Timeout API |
|---|---|---|---|
| `DispatchMessages`, `DispatchAccountEvents` | `identity.maintenance.dispatch` | 12 минут | 11 минут |
| Все семь `Purge*`, `PruneOidcGrants` | `identity.maintenance.cleanup` | 2 минуты | 2 минуты |
| `ReportHeartbeat` | `identity.maintenance.heartbeat` | 10 секунд | 10 секунд |

Оба метода `Dispatch*` возвращают серверный поток. Все десять запросов операций пусты.
Клиент не задаёт размер пакета, временные границы, срок хранения, интервал отправки или timeout провайдера.
Семь `Purge*` возвращают неотрицательный `int64 deleted_count` из проверенного неотрицательного результата команды.
Ответ `PruneOidcGrants` пуст, поскольку команда возвращает `Unit`. `PurgeExpiredRateLimits` суммирует просроченные
buckets и operation claims. `PurgeAcknowledgedEvents` считает удалённые сообщения outbox, а не доставки подписчикам.
Все временные границы вычисляет API по внедрённым часам. Минимальный срок жизни OIDC grants — сутки.
Пустой успех, повтор очистки и нулевой счётчик нормальны.

### Данные и отображение исходов

`message_id` повторно использует `messaging.v1.MessageId`, `event_id` — `events.v1.AccountEventId`.
Это UUID из 16 байт в сетевом порядке RFC 4122. Отсутствие ID, другая длина и нулевой UUID недопустимы.
`consumer_id` непустой, до 64 символов. Новый `maintenance.v1.WorkerInstanceId` содержит непустой канонический UUID
запуска процесса в формате D, ровно 36 символов. Идентификаторы непрозрачны, имена хостов и персональные значения
не допускаются. В новой схеме нет содержимого сообщения, аккаунта, адресата, провайдера, исключения
или произвольного текста. Строковый код ошибки ограничен перечнем ниже.
Enum отображляются явно на границе без приведения порядковых номеров текущих C# enum. Ноль — `UNSPECIFIED`.

| Wire outcome | Источник и семантика |
|---|---|
| `MessageDispatchOutcome.SENT` | `MessageProcessingOutcome.Sent`, после commit |
| `MessageDispatchOutcome.RETRY_SCHEDULED` | `MessageProcessingOutcome.Retry`, после commit |
| `MessageDispatchOutcome.DISCARDED` | `MessageProcessingOutcome.Discarded`, после commit |
| `MessageDispatchOutcome.ROW_CHANGED` | `MessageProcessingOutcome.RowChanged`, после освобождения claim |
| `MessageDispatchOutcome.NOT_ATTEMPTED` | `DeliveryOutcome.NotAttempted`, claim освобождён без расхода retry budget |
| `AccountEventDispatchOutcome.ACKNOWLEDGED` | Успешный commit `AcknowledgeAsync` |
| `AccountEventDispatchOutcome.RETRY_SCHEDULED` | Успешный commit `RegisterFailureAsync` |
| `AccountEventDispatchOutcome.PERMANENTLY_FAILED` | Успешный commit `MarkFailedAsync` |
| `AccountEventDispatchOutcome.ROW_CHANGED` | Persistence вернул false, claim или transaction освобождены |

`ROW_CHANGED` сообщает о конкуренции или попытке обработки, не обещая сохранённого изменения.
`NothingDue` завершает поток без элемента. Сводный текущий `DispatchOutcome.Processed` не означает `SENT`.
Диспетчер событий должен сообщать типизированные результаты каждого элемента и учитывать ответы хранилища.
Сохраняются повторы, порядок доставки подписчику и хранение окончательно неудачных доставок.

`attempt` — номер доменной попытки текущего цикла, включая ошибку подготовки, если она расходует попытку.
Для discarded номер сохраняется до удаления строки. `duration_ms` неотрицателен и охватывает весь цикл,
включая подготовку, по монотонным меткам `TimeProvider`. `attempted` истинен только при попытке отправки провайдеру.
Подготовка и конкуренция за строку сами по себе его не выставляют. Успешная отправка не содержит `error_code`.

Разрешены только `PROVIDER_UNAVAILABLE`, `PROVIDER_CHANNEL_MISMATCH`, `PROVIDER_FAILED`, `PREPARATION_FAILED`,
`ROW_CHANGED`, `PROVIDER_RATE_LIMITED`, `BATCH_CANCELLED`. Другие ошибки подготовки и провайдера нормализуются
в `PREPARATION_FAILED` и `PROVIDER_FAILED` соответственно. Текст провайдера не передаётся.
Неотправленные элементы после ограничения частоты или отмены становятся `NOT_ATTEMPTED` только после сохранённого
освобождения claim, с `attempt=0`, `attempted=false` и без изменения retry state агрегата.
Коды — `PROVIDER_RATE_LIMITED` или `BATCH_CANCELLED` соответственно.
429 для уже отправленного элемента — неудачная попытка отправки, следующие неотправленные элементы — `NOT_ATTEMPTED`.
Прерванный после отправки запроса вызов — внутренний Unknown с обычным сохранением состояния для повтора,
а не `NOT_ATTEMPTED`.

### Пакеты, долговечность и перезапуск

Размер пакета задаёт API, по умолчанию 50, допустимо 1..100. Для событий предел общий по всем подписчикам.
Это предел захвата строк и буфера результатов, а не число элементов потока. Короткая транзакция атомарно захватывает
доступные строки через `FOR UPDATE SKIP LOCKED`. Сохранённые leases исключают параллельную обработку
до завершения или безопасного восстановления. Блокировки БД освобождаются до внешнего вызова.
Каждый агрегат завершается отдельной бизнес-транзакцией. Результаты пакета буферизуются, пока все отправленные
элементы не получат сохранённый исход, а `ROW_CHANGED` и `NOT_ATTEMPTED` — освобождённый claim.
Затем выдаются отдельные ответы без блокировок и leases. Успех до commit запрещён.
Если пакет падает посередине, невыданный буфер отбрасывается и RPC падает. Уже сохранённая работа остаётся в БД.

API повторяет ограниченные пакеты до полного сканирования без доступных строк, срок обработки которых наступил.
После неполного пакета также нужен финальный пустой проход. Будущие повторы не ожидаются.
Задержанный или неудачный подписчик не блокирует остальные. Внутри подписчика порядок сохраняется,
отложенный первый элемент не обходится. Конкурентно заблокированную строку может забрать следующий вызов.
`ROW_CHANGED` требует переоценки. Проход только с конкуренцией завершается до следующего Quartz tick,
без бесконечного цикла. Обратное давление действует между пакетами, неограниченной очереди в памяти нет.

Через 10 минут API перестаёт начинать пакеты и завершает текущий ограниченный пакет, затем возвращает OK.
Жёсткий timeout 11 минут ограничивает завершение, deadline Worker 12 минут позволяет наблюдать ответ API.
Отмена прекращает новые захваты, заканчивает нужное сохранение после отправки и освобождает claims.
Оставшиеся строки подхватывает следующий tick. Автоматические параллельные вызовы и прозрачные повторы dispatch
запрещены. Новый запуск задания читает сохранённое состояние. При отсутствии работы поток пуст и завершается OK.
SMTP и доставка событий продуктам допускают повторы. Disconnect не отменяет внешний эффект.
Exactly once и повторная выдача прогресса не обещаются. После перезапуска Worker делает новый вызов.
Потерянный элемент потока не отменяет сохранённый исход.

### Ошибки

| Условие | gRPC status или результат |
|---|---|
| Токен отсутствует, истёк, malformed или audience неверна | `UNAUTHENTICATED` |
| Валидный токен, неверный grant/client/presenter или нет scope | `PERMISSION_DENIED` |
| Неверный UUID/instance id, unspecified или unknown enum | `INVALID_ARGUMENT` до побочных эффектов |
| Нет работы или просроченных строк, повтор cleanup или heartbeat | `OK`, пустой поток, zero count или новый heartbeat |
| Ошибка провайдера, нет ack, повреждённое сохранённое событие | Исход элемента, поток `OK` при успешном сохранении |
| Конкурентная мутация строки | `ROW_CHANGED` после release, не `NOT_FOUND`/`ABORTED` всего потока |
| Отмена клиента / истёк deadline | `CANCELLED` / `DEADLINE_EXCEEDED`, выданные результаты действительны |
| Временная недоступность БД/API | `UNAVAILABLE`, невыданный прогресс пакета не повторяется |
| Неожиданная ошибка реализации | `INTERNAL`, безопасное сообщение без исключения и содержимого сообщения |

### Heartbeat и ListWorkers

Только `ReportHeartbeat` получает worker identity и `WorkerExecutionState` со значениями `IDLE`/`EXECUTING`.
Неизвестный enum и `UNSPECIFIED` отклоняются. Worker шлёт heartbeat каждые 5 секунд и при переходах состояния.
Executing означает хотя бы одно активное задание, включая перекрывающиеся разные jobs.
Ответ `heartbeat_at` — время API после сохранённого upsert, клиентского timestamp нет.
Присутствие общее для реплик API и независимо от Quartz, без словаря в памяти процесса.
После трёх пропущенных check-ins (15 секунд) instance устаревает. Query исключает устаревшие строки,
heartbeat upsert удаляет просроченное присутствие. После рестарта используется новый ID запуска, старый истекает.
RAM Quartz заново создаёт расписания и не восстанавливает сохранённые задания.

`IdentityOperationsService.ListWorkers` и `WorkerSummary` неизменны. `instance_id` отображается в
`AdminWorkerView.InstanceId`, `heartbeat_at` — в `HeartbeatAt`, state — в `idle`/`executing`, `leader=true`
для единственного настроенного активного scheduler. Схема maintenance не импортирует admin service.

## 1.0.3 — 8 декабря 2026

Решение владельца от 8 декабря 2026 года: ревизии удалены во всех контрактах. Свежесть и порядок сущности определяет её
`updated_at`; счётчика нет.

- **Предусловие мутации.** `MutationContext.expected_revision` (int64) заменено на `optional google.protobuf.Timestamp revision`
  с тем же номером 2. Клиент отправляет значение `updated_at`, которое видел при чтении. Отсутствие — без проверки; несовпадение
  — `ABORTED`. Значение вне диапазона `Timestamp` — `INVALID_ARGUMENT` (поле `mutation.revision`).
- **Квитанция.** `MutationReceipt.revision` заменено на `google.protobuf.Timestamp updated_at` (номер 2), `completed_at` удалено,
  `replayed = 3`. `updated_at` — значение сущности после мутации; повтор с тем же `mutation_id` возвращает исходное значение.
  Любая мутация Identity admin (включая отвязку внешнего входа и повтор без изменений) продвигает `updated_at` аккаунта.
- **Сущности и ответы.** Поля `revision` заменены на `google.protobuf.Timestamp updated_at` с теми же номерами в Billing
  (`AdminOffer`, `OfferPrice`), Fit (`ConnectionStatus`), Folio (`LicenseSummary`, `LicenseGroup`, `Product`, `FeatureFlag`) и
  Identity (`AdminAccount`, `ContactPoint`, `AccountRoles`). `RetrySyncJobRequest.connection_revision` остаётся предусловием,
  тип — `Timestamp`.
- **События аккаунта.** `AccountEvent.account_revision` удалено; `occurred_at` заменено на `updated_at = 3` — `UpdatedAt` аккаунта,
  строго возрастающий по аккаунту. Подписчик упорядочивает события одного аккаунта по нему; старое событие не отменяет tombstone.
  Варианты `oneof` перенумерованы: `created = 4`, `updated = 5` (бывший `profile_updated`), `disabled = 6`, `enabled = 7`, `deleted = 8`.
- **Ошибки.** Несовпадение `revision` и конфликт записи — `ABORTED`. Совместимость с 1.0.2 не сохраняется (политика v1).

## 1.0.2 — 8 декабря 2026

- **Типизированные идентификаторы.** `common.v1.ResourceId` удалён. Идентификаторы сообщений, контактов, внешних входов,
  passkey, staff-сессии, операции, события аккаунта и объектов Billing, Folio и Fit — отдельные сообщения с `bytes value`
  из 16 байт (UUID в порядке RFC 4122). Неверная длина или нулевой UUID — `INVALID_ARGUMENT`. Строковые идентификаторы
  (`MutationId`, `ApplicationId`, `ClientId`, `WorkerInstanceId`, `ProviderId`, `SkuId`) обёрнуты в сообщения с `string value`;
  `ProductId` вынесен в `common.v1`. `AccountId` остаётся положительным int64 (десятичная строка в JSON).
- **Постраничное чтение.** `PageRequest` — `optional string token` и `int32 limit` вместо `page`, `page_size`, `query`. Ответы списков
  содержат `optional string next_token` вместо `total`, `page`, `page_size`, `has_more`. Неверный токен — `INVALID_ARGUMENT`
  (поле `page.token`); предел по умолчанию и максимальный предел задаёт Identity.
- **Идемпотентность мутаций.** `MutationContext.mutation_id` — `MutationId` вместо строки. Повтор с тем же `mutation_id` для тех же
  оператора, цели и содержимого возвращает исходный результат; иное содержимое — `ALREADY_EXISTS`.
- **Служебное.** Добавлен `.editorconfig` для proto (UTF-8, LF, отступ 2 пробела).
