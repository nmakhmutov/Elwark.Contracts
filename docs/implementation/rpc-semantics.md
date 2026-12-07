# K0. Семантика полей исходного черновика Contracts

Срез `099493bba56a23b7ec209eea0bf7880a11dbbd1b`. Здесь 751 уникальное поле в 252 сообщениях,
включая транзитивные типы и общие поля `ErrorDetail` для trailer. Данные о 94 RPC исходного среза, владельцах
и назначении содержатся в [карте потребителей](consumer-inventory.md). Актуальные сигнатуры — в
ручном каталоге; ссылки на proto ниже указывают на исходный коммит, не на изменённые схемы. Исходные декларации описывают черновик. Будущая схема и допуск
определяются [K1.1](../MIGRATION.md#k11-правки-схем-по-41-общего-файла), [§2 и §4.1 мастера][master]
и [каталогом Identity §§3–9][policy] с приоритетом мастера. Для новых полей `roles`, `scheduled_at`,
готового content, изменённого ответа status, типа события и `GetAccessContext` в исходном дескрипторе
не было деклараций. В K0 зафиксированы известные ограничения и поведение текущей схемы, а также принятые
цели и исключения. Отмеченные ниже открытые wire-правила и пределы сверяются на M01.

## AccountRead перед первым выпуском

По решению владельца от 4 декабря 2026 года в подготовленной схеме удалены только `AccountSummary.revision = 7` и `AccountDeliveryState.revision = 3`. В текущей схеме резервов нет, `available_channels = 3`. Таблицы исходного среза ниже — исторический инвентарь M00, а не описание текущих номеров и полей. Текущий профиль отражает подтверждённые записи PostgreSQL. Identity защищает конкурирующие обновления по исходному `xmin` и новые строки ограничениями уникальности. Read-запросы не выделяют ревизию и не меняют данные. `AccountEvent.account_revision` и ревизии мутаций относятся к своим контрактам.

| Метод | Допуск и выдача | Deadline |
| --- | --- | --- |
| `GetAccount` | Зарегистрированные Folio и Fit с разрешением `GetAccount`. Активный или отключённый аккаунт возвращает ID, имя, locale, time zone, optional avatar и статус. Удалённый аккаунт возвращает ID и `DELETED`, scalar-поля профиля пусты, avatar отсутствует. Отсутствующий ID даёт `NOT_FOUND`. | 2 с |
| `BatchGetAccounts` | `BatchGetAccounts` включается отдельно для каждого caller. 0–100 ID, включая повторы, в исходном порядке. Отсутствующий ID возвращается без `account`, остальные аккаунты повторяют форму `GetAccount`. Пустой batch успешен и не обращается к хранилищу. | 3 с |
| `GetAccountState` | `GetAccountState` включается отдельно для каждого caller. Возвращает ID и статус. Дополнительное право `ReadDeliveryChannels` разрешает код `email` при активном аккаунте и подтверждённом основном контакте. В остальных случаях список пуст. Отсутствующий ID даёт `NOT_FOUND`. | 2 с |

Приватный listener принимает native gRPC по HTTP/2. Identity проверяет подпись, issuer, срок токена и audience `identity-accounts`, затем grant `client_credentials`, identity caller, scope `identity.accounts.read` и текущие права. Принадлежность AccountId ресурсу проверяет продукт. Токен, который не проходит аутентификацию, даёт `UNAUTHENTICATED`. Недостаточный допуск или вызов на публичном listener даёт `PERMISSION_DENIED`. Неканонический ID или batch больше 100 даёт `INVALID_ARGUMENT`. Для ошибок сервиса используется стандартный gRPC status и безопасный `ErrorDetail` в `elwark-error-bin`. AccountId — положительная десятичная строка в диапазоне `bigint` без ведущих нулей. Контактные адреса, данные внешнего входа и роли в ответах отсутствуют.

## Присутствие и значения по умолчанию

| Правило | Значение и ограничение |
| --- | --- |
| `S` | Скаляр proto3 без presence. Неотличимое отсутствие читается как `""` для `string`, `false` для `bool`, `0` для числа либо нулевой элемент enum. Эти значения не подтверждают бизнес-валидность, разрешение или успех. |
| `O` | Скаляр `optional` с presence. При отсутствии значение считается незаданным; wire API доступа может читать скалярный default, поэтому сначала проверяется presence. Явно заданное нулевое значение отличается от отсутствия. |
| `M` | Message с presence (включая `optional` message). При отсутствии нет экземпляра. Пустое message и отсутствующее message различаются. При отсутствии обязательность проверяет сервер, если она установлена для этого RPC. |
| `R` | `repeated` или `map` без presence. При отсутствии коллекция пуста. Пустой и отсутствующий список эквивалентны; порядок включён в правило только там, где он подтверждён. В этом срезе map нет. |
| `U` | Член реального oneof. При отсутствии выбранной ветки case unset и payload отсутствует. Выбранный вариант может содержать пустое message; семантическая проверка остаётся серверной. Если wire содержит несколько разных вариантов, protobuf сохраняет последнее встреченное значение case. |

`int32` и `int64` имеют знаковый диапазон 32 и 64 бит. `string` на wire — UTF-8. Для
`google.protobuf.Timestamp` используются секунды и наносекунды допустимого UTC времени; при отсутствии действует `M`.
Заданное пустое `Timestamp` несёт нулевые секунды/наносекунды, то есть эпоху, поэтому presence проверяется отдельно.
`google.protobuf.FieldMask` допускает только согласованные пути typed patch. Маска без путей и отсутствующая маска
требуют отдельной проверки на [G-BASE](#пробелы-k11). Поля импортированных `google.protobuf` принадлежат well-known
типам, перечень ниже охватывает `proto/elwark/**`. Общие поля описаны ниже и наследуют допуск родительского поля.

## Получатели и правила раскрытия

Код в строке выводится по направлению RPC, включая вложенные сообщения. Для входа он указывает сервер, для
ответа — разрешённую вызывающую сторону. Это верхняя граница доступа; допускается только набор, обоснованный
конкретной операцией. Для черновика с открытым составом ответа поля ниже остаются кандидатами и требуют согласования
на K1.1. Общие поля наследуют политику родительского поля, включая ограничение контактов и секретных полей.

| Код | Граница |
| --- | --- |
| `IR`, `PR` | `IR` — Identity AccountRead получает проверенный AccountId от зарегистрированного продукта; `PR` — доверенный продукт получает только текущий безопасный общий профиль/state и коды каналов из разрешённой выборки. Email, телефон, `ProviderKey`, роли и продуктовые баны не выдаются. Потребитель получает текущее состояние, а EF Identity проверяет конкурирующие обновления по исходному `xmin` внутри сервиса. Конкретный вызывающий сценарий по методу сверяется в карте. |
| `IA`, `BI` | `IA` — Identity.Api получает admin/authorization запрос доверенного backend; `BI` — сервер Backoffice для Identity-раздела получает разрешённый минимум. Адрес только через `ContactAdminService.ListContactPoints` в авторизованном Identity-представлении; остальные пути, продуктовые DTO, аудит и логи исключены. |
| `FO`, `FA`, `BA` | `FO` — Folio admin; `FA` — Fit Operations; `BA` — Backoffice.Server под локальными правами продукта. Folio допускает метаданные лицензии/флагов/релизов без адресов, ключей, токенов и сырых платёжных данных. Fit допускает безопасные операционные метаданные без health values, сырых DTO и Google credentials. BFF отдельно выбирает поля браузерного ответа. |
| `EV`, `EW` | `EV` — технически настроенный подписчик видит только тип и разрешённые поля своего события. `EW` — Identity.Worker получает ID и ACK; продуктовый purge status не выдаётся. |
| `MQ`, `MC` | `MQ` — Identity принимает запрос разрешённого caller и в целевой схеме использует готовый текст вместе со своим verified contact. `MC` — тот же вызывающий получает минимальный результат и статус собственной записи без recipient/body/secret. |
| `ST` | Зарегистрированный доверенный backend для staff proof. Только выдача Identity admission/session/UV с безопасной корреляцией. |
| `ER` | `elwark-error-bin` возвращает безопасные поля текущему вызывающему RPC. Нельзя включать данные запроса, адреса, секреты и сырые ошибки провайдера. |
| `X` | Целевого получателя нет. Декларация исключена решением мастера или каталогом, отражена только для среза; M01/K1.1. |
| `BL` | Исторические Folio поля commerce/price. Потребность передаётся Billing, набор wire полей и recipients требуют K1.4/L6. Поля исключены из ответов Folio. |
| `PA` | `ProductAccountService`, целевой состав и необходимость пока открыты. Владелец локального состояния Folio; внешняя выдача только после решения G-FOLIO. |

## Семантические требования к K1.1

<a id="пробелы-k11"></a>

- `BlockAccount` блокирует только вход в Identity по действующей матрице `identity.accounts.write`
  со свежим UV. `UnblockAccount` выполняют вручную `identity.owner` и `identity.admin` со свежим UV.
  Текущее `blocked_until` описано ниже с его тегами и message presence. Из запроса и модели аккаунта
  целевой схемы поле убрать с соблюдением правил совместимости. Срок `ExpiredAt`, автоматическая
  разблокировка и связанная задача планировщика исключены. [Решения владельца][decisions].
- `DeleteAccount` для чужого аккаунта выполняют `identity.owner` и `identity.admin` со свежим UV,
  причиной и аудитом Backoffice. Защиту последнего `identity.owner` проверяет Identity в транзакции
  удаления. Self-сценарий использует отдельную авторизацию и общий локальный обработчик. Ответ
  относится к результату Identity, продуктовая очистка идёт асинхронно. [Решения владельца][decisions].
- `RevokePasskey` для чужого ключа выполняет только `identity.owner` со свежим UV. Согласовать способ
  проверки этой операции отдельно от `RevokeAccountSessions`, который отзывает весь набор сеансов.
  Регистрация чужого ключа и административный обход восстановления исключены. [Решения владельца][decisions].
- Сотрудник читает разрешённый минимум метаданных Google/Microsoft и отвязывает провайдера с защитой
  последнего внешнего входа, даже если у аккаунта есть passkey. Подтверждение владения приходит от
  провайдера. Контакт подтверждает пользователь, Backoffice читает контакты только в разделе Identity.
  Из staff-правки профиля остаётся замена массива `roles` только `identity.owner` со свежим UV.
  [Согласованные соответствия](consumer-inventory.md#согласованные-сопоставления-и-работа-после-m00).
- Продуктовые RPC административного журнала удалить. Backoffice.Server проверяет объединение прав на
  строки своих сервисов до выдачи журнала и «Activity». `identity.owner` и `identity.admin` читают
  Identity, `folio.admin` — Folio, `fit.admin` — Fit, `billing.admin` — Billing. Роли просмотра
  не дают чтение журнала. [Мастер §2.7][audit], [Решения владельца][decisions].
- Из Folio вывести черновые регистрации ключей версий OHTTP, статус в деталях релиза, счётчики старого
  replay-хранилища и поля заказов и сотрудников в сводке Folio. Старые DTO истории проверок заменить
  безопасной выдачей устройств конкретной лицензии с последней версией и временем. История активаций
  остаётся отдельной. Сводка содержит агрегаты лицензий, устройств и релизов со статистикой версий.
  [Карта Folio parity][folio-parity].

Общее правило для строк с `G-*`. Число в колонке — field tag. Тип и presence подтверждены исходником.
При отсутствии отдельного правила K1.1 должен утвердить обязательность, реакцию на пустой/нулевой ввод,
диапазон, размер коллекции, нормализацию/закрытый словарь строк или точное поле безопасного ответа, если
они применимы. Из типа поля или имени DTO такие ограничения не следуют.

| ID | Владелец и оставшееся решение |
| --- | --- |
| G-BASE | Contracts и владельцы API — семантическая валидация общих типов по операциям, пределы размеров, first-write/replay, field mask paths и unsafe values, safe codes, deadlines. Базовые сроки из каталога §9: read 2 с, batch/enqueue/event 3 с, mutation 5 с, Authorize 2 с. Точный контракт метода — K1.1. |
| G-READ | Identity/Contracts, затем Folio/Fit — безопасная выдача профиля/state, отсутствие/недоступность отдельных аккаунтов, локальная принадлежность и словари каналов/поиска. Каталог указывает `identity.accounts.read`. Для Fit подтверждён `GetAccount`, дополнительные методы требуют проверки конкретного вызывающего сценария и регистрации. M01/M03/H1–H2. |
| G-ADMIN | Identity/Backoffice/Contracts — применить принятую политику staff-операций выше. Убрать legacy application filters и staff profile patch, определить безопасную выборку и адресные фильтры. Чтение и замена `roles` объявляются в K1.1 по allowlist §2.3. Форма отдельных проверок доступа и защиты последнего владельца и доказательства выполнения — K1.1/I6/I7/B3. |
| G-MSG | Identity/Contracts и продукты — новый ready content (email subject/text/optional html), точные пределы тела/ключа, channel policy и безопасные метаданные очереди. `scheduled_at` обязателен для новой записи; незаданное/невалидное время → `INVALID_ARGUMENT`, дата ≤ now доступна сразу. Повтор принятого caller/key игнорирует новое тело, дату и AccountId. Cleanup после success или пятой ошибки освобождает ключ. Три целевых результата `pending`, `sent`, `not_found` вычисляются по наличию строки и `ProcessedAt`. В B3 читаются безопасные метаданные и агрегаты текущей очереди. После очистки история состояния недоступна. Тела, адреса, секреты, ручная отмена/повтор и reconciliation исключены. Форма ответа и wire-значения — K1.1/I7/B3. M01/M04/M08/M09. |
| G-EVENT | Identity/Contracts/подписчики — `<домен>.<событие>.v<N>`, проверка unset/unknown case, безопасные поля и per-receiver scopes. Identity владеет событиями. `AccountDeleted` предназначен Folio, Fit, техническому подписчику I6 и Billing после решения L0. До него Billing не обрабатывает событие и ничего не стирает. ACK подтверждает устойчивый приём или применение, физическая очистка проверяется отдельно. Backoffice не подписывается. Для `AccountCreated`, `ProfileUpdated`, `AccountDisabled`, `AccountEnabled` обязательные продуктовые подписчики не подтверждены. `AccountEnabled` (`elwark.identity.account.enabled.v1`, парный к `elwark.identity.account.disabled.v1`) Identity публикует атомарно с ручной разблокировкой входа сотрудником; подписчик вправе его игнорировать; доставка идемпотентна по `event_id` и упорядочивается по `account_revision`, как и остальные события. `StaffGrantChanged` удаляется. M01/M05. [BILL-12][billing]. |
| G-STAFF | Identity/Backoffice/Contracts — `AuthorizeOperation` черновика использует scope `identity.staff.authorize` из каталога §5. Отдельный целевой `GetAccessContext` описан для Backoffice, scope контекста `identity.staff.context` берётся из [дополнений Contracts][contract-gaps]. Границы legacy `permission`/`operation_hash`, точная схема и финальные scopes требуют K1.1 перед I7/B1–B3. |
| G-FOLIO | Folio/Backoffice/Contracts — применить утверждённые цели задачи 07 и B0. Уточнить safe allowlist, фильтры и пределы для новой карточки устройств и сводки, метаданные каталога/релизов/storage и форму доступа к локальным данным `ProductAccountService`. Исторические регистрации ключей версий и DTO проверок остаются в таблице среза до M01. Запланированные роли и права сверяются по карте потребителей. M01/M06/M08. |
| G-FIT | Fit/Backoffice/Contracts — словари статусов, фильтры дат и границы range/generation, допустимый safe view, проверка `fit.operations.read` и `fit.sync.retry` по матрице ролей. Секреты и health values исключены. M01/M09. |
| G-BILL | Billing/Contracts — K1.4 до L1. Локальный реестр описывает старый SPA и согласованный целевой граф. В срезе нет Billing proto и .NET-сервиса. Точные схемы и безопасные поля checkout, своих чеков, событий и административных чтений/записей закрепляются по плану Billing. L0 отдельно определяет провайдера, источник чека и хранение финансовых данных. Платёжная интеграция Fit условна после L7. [Инвентарь Billing][billing]. |
| G-DROP | Contracts — удалить исключённые объявления на M01/K1.1. Policy и wire-допуск для исключённых полей не требуются. Основание и последующая замена в карте потребителей. |

## Enum и oneof

Нулевые enum members описывают wire default. Неизвестный ненулевой enum или поле сами по себе не подтверждают
успех или поддерживаемое действие. K1.1 фиксирует реакцию по RPC. `AccountEvent.event` unset не даёт основания для
ACK о применении, `EnqueueMessageRequest.payload` unset не даёт основания считать действительным старое сообщение.
Точный статус для unset, неизвестной ветки и несовпадающей версии — соответствующий пробел. Целевая очередь убирает
business oneof полностью.

- `elwark.identity.accounts.v1.AccountState` — `ACCOUNT_STATE_UNSPECIFIED=0`, `ACCOUNT_STATE_ACTIVE=1`, `ACCOUNT_STATE_DISABLED=2`, `ACCOUNT_STATE_DELETED=3`. Состояние Identity без product access. [Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/accounts/v1/models.proto#L9).
- `elwark.identity.events.v1.DeliveryAckOutcome` — `DELIVERY_ACK_OUTCOME_UNSPECIFIED=0`, `DELIVERY_ACK_OUTCOME_APPLIED=1`, `DELIVERY_ACK_OUTCOME_ALREADY_APPLIED=2`, `DELIVERY_ACK_OUTCOME_STALE_IGNORED=3`. Признак подтверждённого durable применения из draft; нулевой результат не подтверждает ACK. [Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/events/v1/account_events_receiver_service.proto#L40).
- `elwark.identity.messaging.v1.MessageStatus` — `MESSAGE_STATUS_UNSPECIFIED=0`, `MESSAGE_STATUS_QUEUED=1`, `MESSAGE_STATUS_PREPARING=2`, `MESSAGE_STATUS_SENDING=3`, `MESSAGE_STATUS_RETRY_WAIT=4`, `MESSAGE_STATUS_PROVIDER_ACCEPTED=5`, `MESSAGE_STATUS_DELIVERED=6`, `MESSAGE_STATUS_BOUNCED=7`, `MESSAGE_STATUS_CANCELLED=8`, `MESSAGE_STATUS_EXPIRED=9`, `MESSAGE_STATUS_FAILED=10`, `MESSAGE_STATUS_DELIVERY_UNKNOWN=11`. Только старый жизненный цикл; новый описан в G-MSG. [Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/messaging/v1/messaging_service.proto#L10).

- `elwark.identity.events.v1.AccountEvent.event` — `created` (10), `profile_updated` (11), `disabled` (12), `deleted` (13), `staff_grant_changed` (14); в текущем proto добавлен `enabled` (9). Источник и типы вариантов приведены в таблице сообщения.
- `elwark.identity.messaging.v1.EnqueueMessageRequest.payload` — `folio_license_issued` (10), `folio_license_key` (11), `fit_sync_attention` (12). Источник и типы вариантов приведены в таблице сообщения.

## Поля по исходным файлам

### `elwark/common/v1/types.proto`

[Исходник](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/common/v1/types.proto).

#### `elwark.common.v1.AccountId`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/common/v1/types.proto#L9). Получатели по RPC: `BA`, `BI`, `BL`, `EV`, `FA`, `FO`, `IA`, `IR`, `MQ`, `PA`, `PR`, `ST`, `X`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.common.v1.AccountId.value` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/common/v1/types.proto#L10) | `string` | `S` | `BA`, `BI`, `BL`, `EV`, `FA`, `FO`, `IA`, `IR`, `MQ`, `PA`, `PR`, `ST`, `X` | Положительный bigint 1…9223372036854775807, десятичная строка. Пустое значение недопустимо; в JavaScript сохранять строкой. Политику ведущих нулей уточнить в G-BASE. |

#### `elwark.common.v1.ResourceId`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/common/v1/types.proto#L12). Получатели по RPC: `BA`, `BI`, `BL`, `FA`, `FO`, `IA`, `MC`, `MQ`, `PA`, `ST`, `X`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.common.v1.ResourceId.value` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/common/v1/types.proto#L13) | `string` | `S` | `BA`, `BI`, `BL`, `FA`, `FO`, `IA`, `MC`, `MQ`, `PA`, `ST`, `X` | UUID в канонической записи в нижнем регистре. Пустая строка не является UUID. |

#### `elwark.common.v1.LocalDate`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/common/v1/types.proto#L15). Получатели по RPC: `BA`, `FA`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.common.v1.LocalDate.year` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/common/v1/types.proto#L16) | `int32` | `S` | `BA`, `FA` | Год календарной даты. Поддерживаемые годы и отсутствие даты — G-BASE. |
| `elwark.common.v1.LocalDate.month` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/common/v1/types.proto#L17) | `int32` | `S` | `BA`, `FA` | Месяц 1…12. Ноль не образует календарную дату. |
| `elwark.common.v1.LocalDate.day` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/common/v1/types.proto#L18) | `int32` | `S` | `BA`, `FA` | День 1…число дней месяца с учётом года. Ноль не образует календарную дату. |

#### `elwark.common.v1.PageRequest`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/common/v1/types.proto#L20). Получатели по RPC: `BL`, `FA`, `FO`, `IA`, `PA`, `X`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.common.v1.PageRequest.page` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/common/v1/types.proto#L21) | `int32` | `S` | `BL`, `FA`, `FO`, `IA`, `PA`, `X` | Номер страницы ≥1. Ноль от wire не удовлетворяет правилу. |
| `elwark.common.v1.PageRequest.page_size` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/common/v1/types.proto#L22) | `int32` | `S` | `BL`, `FA`, `FO`, `IA`, `PA`, `X` | Ноль → 25; максимум 100. Поведение для отрицательного и превышения — G-BASE. |
| `elwark.common.v1.PageRequest.query` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/common/v1/types.proto#L23) | `string` | `S` | `BL`, `FA`, `FO`, `IA`, `PA`, `X` | ≤200. Поисковый ввод с адресом не логировать и не помещать в URL браузера. Фильтры и единица длины — G-BASE. |

#### `elwark.common.v1.MutationContext`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/common/v1/types.proto#L25). Получатели по RPC: `BL`, `FA`, `FO`, `IA`, `PA`, `X`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.common.v1.MutationContext.mutation_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/common/v1/types.proto#L26) | `string` | `S` | `BL`, `FA`, `FO`, `IA`, `PA`, `X` | Ключ идемпотентности мутации. Канонизация, длина и точный формат — G-BASE. |
| `elwark.common.v1.MutationContext.expected_revision` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/common/v1/types.proto#L27) | `optional int64` | `O` | `BL`, `FA`, `FO`, `IA`, `PA`, `X` | Отсутствие означает, что клиент не передал ожидаемую ревизию. Конфликт → `ABORTED`; обязательность по операции — G-BASE. |
| `elwark.common.v1.MutationContext.reason` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/common/v1/types.proto#L28) | `string` | `S` | `BL`, `FA`, `FO`, `IA`, `PA`, `X` | 1…512 по каталогу §9. Короткая безопасная причина, без секретов и тел запросов. Единица длины — G-BASE. |

#### `elwark.common.v1.MutationReceipt`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/common/v1/types.proto#L30). Получатели по RPC: `BA`, `BI`, `BL`, `X`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.common.v1.MutationReceipt.operation_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/common/v1/types.proto#L31) | `elwark.common.v1.ResourceId` | `M` | `BA`, `BI`, `BL`, `X` | ID подтверждённой операции. Видимость и обязательность согласно RPC. |
| `elwark.common.v1.MutationReceipt.revision` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/common/v1/types.proto#L32) | `int64` | `S` | `BA`, `BI`, `BL`, `X` | G-BASE |
| `elwark.common.v1.MutationReceipt.completed_at` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/common/v1/types.proto#L33) | `google.protobuf.Timestamp` | `M` | `BA`, `BI`, `BL`, `X` | G-BASE |
| `elwark.common.v1.MutationReceipt.replayed` | [4](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/common/v1/types.proto#L34) | `bool` | `S` | `BA`, `BI`, `BL`, `X` | Признак выдачи предыдущего результата. Правило повторов конкретной мутации — G-BASE. |

#### `elwark.common.v1.FieldViolation`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/common/v1/types.proto#L36). Получатели по RPC: `ER`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.common.v1.FieldViolation.field` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/common/v1/types.proto#L37) | `string` | `S` | `ER` | Путь поля; только безопасное имя, без значения. |
| `elwark.common.v1.FieldViolation.rule` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/common/v1/types.proto#L38) | `string` | `S` | `ER` | Безопасный идентификатор правила; исключены введённые значения и секреты. |

#### `elwark.common.v1.ErrorDetail`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/common/v1/types.proto#L40). Получатели по RPC: `ER`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.common.v1.ErrorDetail.code` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/common/v1/types.proto#L41) | `string` | `S` | `ER` | Машиночитаемый безопасный код. Перечень по методу — G-BASE. |
| `elwark.common.v1.ErrorDetail.trace_id` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/common/v1/types.proto#L42) | `string` | `S` | `ER` | Идентификатор корреляции для диагностики. Формат и допустимое распространение — G-BASE. |
| `elwark.common.v1.ErrorDetail.retry_after_ms` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/common/v1/types.proto#L43) | `optional int64` | `O` | `ER` | Опциональная задержка в миллисекундах. Когда допустим повтор и максимальная задержка — G-BASE. |
| `elwark.common.v1.ErrorDetail.violations` | [4](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/common/v1/types.proto#L44) | `repeated elwark.common.v1.FieldViolation` | `R` | `ER` | Безопасные нарушения полей для вызывающей стороны, без введённых значений. |
### `elwark/communication/v1/message_delivery_authorization_service.proto`

[Исходник](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/communication/v1/message_delivery_authorization_service.proto).

#### `elwark.communication.v1.CheckDeliveryRequest`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/communication/v1/message_delivery_authorization_service.proto#L13). Получатели по RPC: `X`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.communication.v1.CheckDeliveryRequest.source_message_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/communication/v1/message_delivery_authorization_service.proto#L14) | `string` | `S` | `X` | G-DROP |
| `elwark.communication.v1.CheckDeliveryRequest.account_id` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/communication/v1/message_delivery_authorization_service.proto#L15) | `elwark.common.v1.AccountId` | `M` | `X` | G-DROP · правило вложенного типа |
| `elwark.communication.v1.CheckDeliveryRequest.message_type` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/communication/v1/message_delivery_authorization_service.proto#L16) | `string` | `S` | `X` | G-DROP |
| `elwark.communication.v1.CheckDeliveryRequest.payload_hash` | [4](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/communication/v1/message_delivery_authorization_service.proto#L17) | `string` | `S` | `X` | Поле исключённого callback Identity → продукт; целевого получателя нет. G-DROP. |
| `elwark.communication.v1.CheckDeliveryRequest.channel_code` | [5](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/communication/v1/message_delivery_authorization_service.proto#L18) | `string` | `S` | `X` | G-DROP |

#### `elwark.communication.v1.CheckDeliveryResponse`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/communication/v1/message_delivery_authorization_service.proto#L21). Получатели по RPC: `X`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.communication.v1.CheckDeliveryResponse.allowed` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/communication/v1/message_delivery_authorization_service.proto#L22) | `bool` | `S` | `X` | G-DROP |
| `elwark.communication.v1.CheckDeliveryResponse.payload_hash` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/communication/v1/message_delivery_authorization_service.proto#L23) | `string` | `S` | `X` | Ответ исключённого callback; целевого получателя нет. G-DROP. |
| `elwark.communication.v1.CheckDeliveryResponse.reason_code` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/communication/v1/message_delivery_authorization_service.proto#L24) | `optional string` | `O` | `X` | G-DROP |
### `elwark/fit/admin/v1/models.proto`

[Исходник](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/fit/admin/v1/models.proto).

#### `elwark.fit.admin.v1.ConnectionStatus`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/fit/admin/v1/models.proto#L10). Получатели по RPC: `BA`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.fit.admin.v1.ConnectionStatus.connection_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/fit/admin/v1/models.proto#L11) | `elwark.common.v1.ResourceId` | `M` | `BA` | G-FIT · правило вложенного типа |
| `elwark.fit.admin.v1.ConnectionStatus.account_id` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/fit/admin/v1/models.proto#L12) | `elwark.common.v1.AccountId` | `M` | `BA` | G-FIT · правило вложенного типа |
| `elwark.fit.admin.v1.ConnectionStatus.provider_id` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/fit/admin/v1/models.proto#L13) | `string` | `S` | `BA` | G-FIT |
| `elwark.fit.admin.v1.ConnectionStatus.state` | [4](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/fit/admin/v1/models.proto#L14) | `string` | `S` | `BA` | G-FIT |
| `elwark.fit.admin.v1.ConnectionStatus.capability_codes` | [5](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/fit/admin/v1/models.proto#L15) | `repeated string` | `R` | `BA` | Операционные коды возможностей. Нет измерений, токенов или raw health payload. Словарь — G-FIT. |
| `elwark.fit.admin.v1.ConnectionStatus.last_synced_at` | [6](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/fit/admin/v1/models.proto#L16) | `google.protobuf.Timestamp` | `M` | `BA` | G-FIT |
| `elwark.fit.admin.v1.ConnectionStatus.error_code` | [7](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/fit/admin/v1/models.proto#L17) | `optional string` | `O` | `BA` | G-FIT |
| `elwark.fit.admin.v1.ConnectionStatus.revision` | [8](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/fit/admin/v1/models.proto#L18) | `int64` | `S` | `BA` | G-FIT |

#### `elwark.fit.admin.v1.SyncJobStatus`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/fit/admin/v1/models.proto#L20). Получатели по RPC: `BA`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.fit.admin.v1.SyncJobStatus.job_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/fit/admin/v1/models.proto#L21) | `elwark.common.v1.ResourceId` | `M` | `BA` | G-FIT · правило вложенного типа |
| `elwark.fit.admin.v1.SyncJobStatus.connection_id` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/fit/admin/v1/models.proto#L22) | `elwark.common.v1.ResourceId` | `M` | `BA` | G-FIT · правило вложенного типа |
| `elwark.fit.admin.v1.SyncJobStatus.from` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/fit/admin/v1/models.proto#L23) | `elwark.common.v1.LocalDate` | `M` | `BA` | G-FIT · правило вложенного типа |
| `elwark.fit.admin.v1.SyncJobStatus.to` | [4](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/fit/admin/v1/models.proto#L24) | `elwark.common.v1.LocalDate` | `M` | `BA` | G-FIT · правило вложенного типа |
| `elwark.fit.admin.v1.SyncJobStatus.data_types` | [5](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/fit/admin/v1/models.proto#L25) | `repeated string` | `R` | `BA` | Коды типов задания. Имена health-метрик и объём выдачи сверить с approved safe view, без значений метрик. G-FIT. |
| `elwark.fit.admin.v1.SyncJobStatus.status` | [6](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/fit/admin/v1/models.proto#L26) | `string` | `S` | `BA` | G-FIT |
| `elwark.fit.admin.v1.SyncJobStatus.progress_percent` | [7](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/fit/admin/v1/models.proto#L27) | `int32` | `S` | `BA` | Проценты; точная валидация диапазона, округления и значения при неизвестном прогрессе — G-FIT. |
| `elwark.fit.admin.v1.SyncJobStatus.attempts` | [8](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/fit/admin/v1/models.proto#L28) | `int32` | `S` | `BA` | G-FIT |
| `elwark.fit.admin.v1.SyncJobStatus.generation` | [9](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/fit/admin/v1/models.proto#L29) | `int64` | `S` | `BA` | Локальная generation, препятствующая применению устаревшего задания. Граничные значения — G-FIT. |

#### `elwark.fit.admin.v1.ProviderStatus`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/fit/admin/v1/models.proto#L31). Получатели по RPC: `BA`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.fit.admin.v1.ProviderStatus.provider_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/fit/admin/v1/models.proto#L32) | `string` | `S` | `BA` | G-FIT |
| `elwark.fit.admin.v1.ProviderStatus.enabled` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/fit/admin/v1/models.proto#L33) | `bool` | `S` | `BA` | G-FIT |
| `elwark.fit.admin.v1.ProviderStatus.capabilities` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/fit/admin/v1/models.proto#L34) | `repeated string` | `R` | `BA` | G-FIT |
| `elwark.fit.admin.v1.ProviderStatus.service_state` | [4](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/fit/admin/v1/models.proto#L35) | `string` | `S` | `BA` | G-FIT |

#### `elwark.fit.admin.v1.OperationAuditEvent`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/fit/admin/v1/models.proto#L37). Получатели по RPC: `X`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.fit.admin.v1.OperationAuditEvent.event_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/fit/admin/v1/models.proto#L38) | `elwark.common.v1.ResourceId` | `M` | `X` | G-DROP · правило вложенного типа |
| `elwark.fit.admin.v1.OperationAuditEvent.actor_account_id` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/fit/admin/v1/models.proto#L39) | `elwark.common.v1.AccountId` | `M` | `X` | G-DROP · правило вложенного типа |
| `elwark.fit.admin.v1.OperationAuditEvent.action` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/fit/admin/v1/models.proto#L40) | `string` | `S` | `X` | G-DROP |
| `elwark.fit.admin.v1.OperationAuditEvent.resource_id` | [4](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/fit/admin/v1/models.proto#L41) | `string` | `S` | `X` | G-DROP |
| `elwark.fit.admin.v1.OperationAuditEvent.occurred_at` | [5](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/fit/admin/v1/models.proto#L42) | `google.protobuf.Timestamp` | `M` | `X` | G-DROP |
| `elwark.fit.admin.v1.OperationAuditEvent.trace_id` | [6](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/fit/admin/v1/models.proto#L43) | `string` | `S` | `X` | G-DROP |
### `elwark/fit/admin/v1/operations_service.proto`

[Исходник](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/fit/admin/v1/operations_service.proto).

#### `elwark.fit.admin.v1.ListConnectionsRequest`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/fit/admin/v1/operations_service.proto#L22). Получатели по RPC: `FA`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.fit.admin.v1.ListConnectionsRequest.page` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/fit/admin/v1/operations_service.proto#L23) | `elwark.common.v1.PageRequest` | `M` | `FA` | G-FIT · правило вложенного типа |
| `elwark.fit.admin.v1.ListConnectionsRequest.account_id` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/fit/admin/v1/operations_service.proto#L24) | `optional elwark.common.v1.AccountId` | `M` | `FA` | G-FIT · правило вложенного типа |
| `elwark.fit.admin.v1.ListConnectionsRequest.provider_id` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/fit/admin/v1/operations_service.proto#L25) | `optional string` | `O` | `FA` | G-FIT |
| `elwark.fit.admin.v1.ListConnectionsRequest.state` | [4](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/fit/admin/v1/operations_service.proto#L26) | `optional string` | `O` | `FA` | G-FIT |

#### `elwark.fit.admin.v1.ListConnectionsResponse`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/fit/admin/v1/operations_service.proto#L29). Получатели по RPC: `BA`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.fit.admin.v1.ListConnectionsResponse.items` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/fit/admin/v1/operations_service.proto#L30) | `repeated elwark.fit.admin.v1.ConnectionStatus` | `R` | `BA` | G-FIT · правило вложенного типа |
| `elwark.fit.admin.v1.ListConnectionsResponse.total` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/fit/admin/v1/operations_service.proto#L31) | `int64` | `S` | `BA` | G-FIT · метаданные выборки, общая пагинация выше |
| `elwark.fit.admin.v1.ListConnectionsResponse.page` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/fit/admin/v1/operations_service.proto#L32) | `int32` | `S` | `BA` | G-FIT · метаданные выборки, общая пагинация выше |
| `elwark.fit.admin.v1.ListConnectionsResponse.page_size` | [4](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/fit/admin/v1/operations_service.proto#L33) | `int32` | `S` | `BA` | G-FIT · метаданные выборки, общая пагинация выше |

#### `elwark.fit.admin.v1.GetConnectionRequest`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/fit/admin/v1/operations_service.proto#L36). Получатели по RPC: `FA`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.fit.admin.v1.GetConnectionRequest.connection_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/fit/admin/v1/operations_service.proto#L37) | `elwark.common.v1.ResourceId` | `M` | `FA` | G-FIT · правило вложенного типа |

#### `elwark.fit.admin.v1.GetConnectionResponse`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/fit/admin/v1/operations_service.proto#L40). Получатели по RPC: `BA`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.fit.admin.v1.GetConnectionResponse.connection` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/fit/admin/v1/operations_service.proto#L41) | `elwark.fit.admin.v1.ConnectionStatus` | `M` | `BA` | G-FIT · правило вложенного типа |

#### `elwark.fit.admin.v1.ListSyncJobsRequest`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/fit/admin/v1/operations_service.proto#L44). Получатели по RPC: `FA`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.fit.admin.v1.ListSyncJobsRequest.page` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/fit/admin/v1/operations_service.proto#L45) | `elwark.common.v1.PageRequest` | `M` | `FA` | G-FIT · правило вложенного типа |
| `elwark.fit.admin.v1.ListSyncJobsRequest.connection_id` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/fit/admin/v1/operations_service.proto#L46) | `optional elwark.common.v1.ResourceId` | `M` | `FA` | G-FIT · правило вложенного типа |
| `elwark.fit.admin.v1.ListSyncJobsRequest.account_id` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/fit/admin/v1/operations_service.proto#L47) | `optional elwark.common.v1.AccountId` | `M` | `FA` | G-FIT · правило вложенного типа |
| `elwark.fit.admin.v1.ListSyncJobsRequest.status` | [4](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/fit/admin/v1/operations_service.proto#L48) | `optional string` | `O` | `FA` | G-FIT |
| `elwark.fit.admin.v1.ListSyncJobsRequest.from` | [5](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/fit/admin/v1/operations_service.proto#L49) | `elwark.common.v1.LocalDate` | `M` | `FA` | G-FIT · правило вложенного типа |
| `elwark.fit.admin.v1.ListSyncJobsRequest.to` | [6](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/fit/admin/v1/operations_service.proto#L50) | `elwark.common.v1.LocalDate` | `M` | `FA` | G-FIT · правило вложенного типа |

#### `elwark.fit.admin.v1.ListSyncJobsResponse`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/fit/admin/v1/operations_service.proto#L53). Получатели по RPC: `BA`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.fit.admin.v1.ListSyncJobsResponse.items` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/fit/admin/v1/operations_service.proto#L54) | `repeated elwark.fit.admin.v1.SyncJobStatus` | `R` | `BA` | G-FIT · правило вложенного типа |
| `elwark.fit.admin.v1.ListSyncJobsResponse.total` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/fit/admin/v1/operations_service.proto#L55) | `int64` | `S` | `BA` | G-FIT · метаданные выборки, общая пагинация выше |
| `elwark.fit.admin.v1.ListSyncJobsResponse.page` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/fit/admin/v1/operations_service.proto#L56) | `int32` | `S` | `BA` | G-FIT · метаданные выборки, общая пагинация выше |
| `elwark.fit.admin.v1.ListSyncJobsResponse.page_size` | [4](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/fit/admin/v1/operations_service.proto#L57) | `int32` | `S` | `BA` | G-FIT · метаданные выборки, общая пагинация выше |

#### `elwark.fit.admin.v1.GetSyncJobRequest`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/fit/admin/v1/operations_service.proto#L60). Получатели по RPC: `FA`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.fit.admin.v1.GetSyncJobRequest.job_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/fit/admin/v1/operations_service.proto#L61) | `elwark.common.v1.ResourceId` | `M` | `FA` | G-FIT · правило вложенного типа |

#### `elwark.fit.admin.v1.GetSyncJobResponse`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/fit/admin/v1/operations_service.proto#L64). Получатели по RPC: `BA`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.fit.admin.v1.GetSyncJobResponse.job` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/fit/admin/v1/operations_service.proto#L65) | `elwark.fit.admin.v1.SyncJobStatus` | `M` | `BA` | G-FIT · правило вложенного типа |

#### `elwark.fit.admin.v1.RetrySyncJobRequest`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/fit/admin/v1/operations_service.proto#L68). Получатели по RPC: `FA`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.fit.admin.v1.RetrySyncJobRequest.job_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/fit/admin/v1/operations_service.proto#L69) | `elwark.common.v1.ResourceId` | `M` | `FA` | G-FIT · правило вложенного типа |
| `elwark.fit.admin.v1.RetrySyncJobRequest.connection_revision` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/fit/admin/v1/operations_service.proto#L70) | `int64` | `S` | `FA` | Ревизия подключения для защиты от устаревшей мутации наряду с локальной generation. Обязательность на runtime — G-FIT. |
| `elwark.fit.admin.v1.RetrySyncJobRequest.mutation` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/fit/admin/v1/operations_service.proto#L71) | `elwark.common.v1.MutationContext` | `M` | `FA` | G-FIT · правило вложенного типа |

#### `elwark.fit.admin.v1.RetrySyncJobResponse`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/fit/admin/v1/operations_service.proto#L74). Получатели по RPC: `BA`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.fit.admin.v1.RetrySyncJobResponse.job` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/fit/admin/v1/operations_service.proto#L75) | `elwark.fit.admin.v1.SyncJobStatus` | `M` | `BA` | G-FIT · правило вложенного типа |

#### `elwark.fit.admin.v1.ListProvidersRequest`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/fit/admin/v1/operations_service.proto#L78). Получатели по RPC: `FA`. Ограничения отдельных полей указаны ниже.
Полей нет.

#### `elwark.fit.admin.v1.ListProvidersResponse`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/fit/admin/v1/operations_service.proto#L80). Получатели по RPC: `BA`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.fit.admin.v1.ListProvidersResponse.providers` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/fit/admin/v1/operations_service.proto#L81) | `repeated elwark.fit.admin.v1.ProviderStatus` | `R` | `BA` | G-FIT · правило вложенного типа |

#### `elwark.fit.admin.v1.GetProviderRequest`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/fit/admin/v1/operations_service.proto#L84). Получатели по RPC: `FA`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.fit.admin.v1.GetProviderRequest.provider_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/fit/admin/v1/operations_service.proto#L85) | `string` | `S` | `FA` | G-FIT |

#### `elwark.fit.admin.v1.GetProviderResponse`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/fit/admin/v1/operations_service.proto#L88). Получатели по RPC: `BA`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.fit.admin.v1.GetProviderResponse.provider` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/fit/admin/v1/operations_service.proto#L89) | `elwark.fit.admin.v1.ProviderStatus` | `M` | `BA` | G-FIT · правило вложенного типа |

#### `elwark.fit.admin.v1.ListAuditEventsRequest`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/fit/admin/v1/operations_service.proto#L92). Получатели по RPC: `X`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.fit.admin.v1.ListAuditEventsRequest.page` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/fit/admin/v1/operations_service.proto#L93) | `elwark.common.v1.PageRequest` | `M` | `X` | G-DROP · правило вложенного типа |
| `elwark.fit.admin.v1.ListAuditEventsRequest.actor_account_id` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/fit/admin/v1/operations_service.proto#L94) | `optional elwark.common.v1.AccountId` | `M` | `X` | G-DROP · правило вложенного типа |
| `elwark.fit.admin.v1.ListAuditEventsRequest.from` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/fit/admin/v1/operations_service.proto#L95) | `google.protobuf.Timestamp` | `M` | `X` | G-DROP |
| `elwark.fit.admin.v1.ListAuditEventsRequest.to` | [4](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/fit/admin/v1/operations_service.proto#L96) | `google.protobuf.Timestamp` | `M` | `X` | G-DROP |
| `elwark.fit.admin.v1.ListAuditEventsRequest.action` | [5](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/fit/admin/v1/operations_service.proto#L97) | `optional string` | `O` | `X` | G-DROP |

#### `elwark.fit.admin.v1.ListAuditEventsResponse`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/fit/admin/v1/operations_service.proto#L100). Получатели по RPC: `X`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.fit.admin.v1.ListAuditEventsResponse.items` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/fit/admin/v1/operations_service.proto#L101) | `repeated elwark.fit.admin.v1.OperationAuditEvent` | `R` | `X` | G-DROP · правило вложенного типа |
| `elwark.fit.admin.v1.ListAuditEventsResponse.total` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/fit/admin/v1/operations_service.proto#L102) | `int64` | `S` | `X` | G-DROP · метаданные выборки, общая пагинация выше |
| `elwark.fit.admin.v1.ListAuditEventsResponse.page` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/fit/admin/v1/operations_service.proto#L103) | `int32` | `S` | `X` | G-DROP · метаданные выборки, общая пагинация выше |
| `elwark.fit.admin.v1.ListAuditEventsResponse.page_size` | [4](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/fit/admin/v1/operations_service.proto#L104) | `int32` | `S` | `X` | G-DROP · метаданные выборки, общая пагинация выше |
### `elwark/folio/admin/v1/audit_service.proto`

[Исходник](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/audit_service.proto).

#### `elwark.folio.admin.v1.ListAuditEventsRequest`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/audit_service.proto#L15). Получатели по RPC: `X`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.ListAuditEventsRequest.page` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/audit_service.proto#L16) | `elwark.common.v1.PageRequest` | `M` | `X` | G-DROP · правило вложенного типа |
| `elwark.folio.admin.v1.ListAuditEventsRequest.actor_account_id` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/audit_service.proto#L17) | `optional elwark.common.v1.AccountId` | `M` | `X` | G-DROP · правило вложенного типа |
| `elwark.folio.admin.v1.ListAuditEventsRequest.from` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/audit_service.proto#L18) | `google.protobuf.Timestamp` | `M` | `X` | G-DROP |
| `elwark.folio.admin.v1.ListAuditEventsRequest.to` | [4](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/audit_service.proto#L19) | `google.protobuf.Timestamp` | `M` | `X` | G-DROP |
| `elwark.folio.admin.v1.ListAuditEventsRequest.action` | [5](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/audit_service.proto#L20) | `optional string` | `O` | `X` | G-DROP |

#### `elwark.folio.admin.v1.ListAuditEventsResponse`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/audit_service.proto#L23). Получатели по RPC: `X`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.ListAuditEventsResponse.items` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/audit_service.proto#L24) | `repeated elwark.folio.admin.v1.ProductAuditEvent` | `R` | `X` | G-DROP · правило вложенного типа |
| `elwark.folio.admin.v1.ListAuditEventsResponse.total` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/audit_service.proto#L25) | `int64` | `S` | `X` | G-DROP · метаданные выборки, общая пагинация выше |
| `elwark.folio.admin.v1.ListAuditEventsResponse.page` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/audit_service.proto#L26) | `int32` | `S` | `X` | G-DROP · метаданные выборки, общая пагинация выше |
| `elwark.folio.admin.v1.ListAuditEventsResponse.page_size` | [4](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/audit_service.proto#L27) | `int32` | `S` | `X` | G-DROP · метаданные выборки, общая пагинация выше |
### `elwark/folio/admin/v1/catalog_service.proto`

[Исходник](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/catalog_service.proto).

#### `elwark.folio.admin.v1.ListProductsRequest`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/catalog_service.proto#L22). Получатели по RPC: `FO`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.ListProductsRequest.page` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/catalog_service.proto#L23) | `elwark.common.v1.PageRequest` | `M` | `FO` | G-FOLIO · правило вложенного типа |

#### `elwark.folio.admin.v1.ListProductsResponse`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/catalog_service.proto#L26). Получатели по RPC: `BA`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.ListProductsResponse.items` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/catalog_service.proto#L27) | `repeated elwark.folio.admin.v1.Product` | `R` | `BA` | G-FOLIO · правило вложенного типа |
| `elwark.folio.admin.v1.ListProductsResponse.total` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/catalog_service.proto#L28) | `int64` | `S` | `BA` | G-FOLIO · метаданные выборки, общая пагинация выше |
| `elwark.folio.admin.v1.ListProductsResponse.page` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/catalog_service.proto#L29) | `int32` | `S` | `BA` | G-FOLIO · метаданные выборки, общая пагинация выше |
| `elwark.folio.admin.v1.ListProductsResponse.page_size` | [4](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/catalog_service.proto#L30) | `int32` | `S` | `BA` | G-FOLIO · метаданные выборки, общая пагинация выше |

#### `elwark.folio.admin.v1.GetProductRequest`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/catalog_service.proto#L33). Получатели по RPC: `FO`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.GetProductRequest.product_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/catalog_service.proto#L34) | `string` | `S` | `FO` | G-FOLIO |

#### `elwark.folio.admin.v1.GetProductResponse`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/catalog_service.proto#L37). Получатели по RPC: `BA`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.GetProductResponse.product` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/catalog_service.proto#L38) | `elwark.folio.admin.v1.ProductDetails` | `M` | `BA` | G-FOLIO · правило вложенного типа |

#### `elwark.folio.admin.v1.UpdateProductRequest`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/catalog_service.proto#L41). Получатели по RPC: `FO`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.UpdateProductRequest.product_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/catalog_service.proto#L42) | `string` | `S` | `FO` | G-FOLIO |
| `elwark.folio.admin.v1.UpdateProductRequest.patch` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/catalog_service.proto#L43) | `elwark.folio.admin.v1.ProductPatch` | `M` | `FO` | G-FOLIO · правило вложенного типа |
| `elwark.folio.admin.v1.UpdateProductRequest.fields` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/catalog_service.proto#L44) | `google.protobuf.FieldMask` | `M` | `FO` | G-FOLIO + G-BASE · whitelist typed patch |
| `elwark.folio.admin.v1.UpdateProductRequest.mutation` | [4](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/catalog_service.proto#L45) | `elwark.common.v1.MutationContext` | `M` | `FO` | G-FOLIO · правило вложенного типа |

#### `elwark.folio.admin.v1.UpdateProductResponse`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/catalog_service.proto#L48). Получатели по RPC: `BA`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.UpdateProductResponse.product` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/catalog_service.proto#L49) | `elwark.folio.admin.v1.Product` | `M` | `BA` | G-FOLIO · правило вложенного типа |

#### `elwark.folio.admin.v1.ListPricesRequest`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/catalog_service.proto#L52). Получатели по RPC: `BL`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.ListPricesRequest.page` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/catalog_service.proto#L53) | `elwark.common.v1.PageRequest` | `M` | `BL` | G-BILL · правило вложенного типа |
| `elwark.folio.admin.v1.ListPricesRequest.product_id` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/catalog_service.proto#L54) | `optional string` | `O` | `BL` | G-BILL |
| `elwark.folio.admin.v1.ListPricesRequest.provider_id` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/catalog_service.proto#L55) | `optional string` | `O` | `BL` | G-BILL |
| `elwark.folio.admin.v1.ListPricesRequest.item_id` | [4](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/catalog_service.proto#L56) | `optional string` | `O` | `BL` | G-BILL |
| `elwark.folio.admin.v1.ListPricesRequest.active` | [5](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/catalog_service.proto#L57) | `optional bool` | `O` | `BL` | G-BILL |

#### `elwark.folio.admin.v1.ListPricesResponse`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/catalog_service.proto#L60). Получатели по RPC: `BL`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.ListPricesResponse.items` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/catalog_service.proto#L61) | `repeated elwark.folio.admin.v1.Price` | `R` | `BL` | G-BILL · правило вложенного типа |
| `elwark.folio.admin.v1.ListPricesResponse.total` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/catalog_service.proto#L62) | `int64` | `S` | `BL` | G-BILL · метаданные выборки, общая пагинация выше |
| `elwark.folio.admin.v1.ListPricesResponse.page` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/catalog_service.proto#L63) | `int32` | `S` | `BL` | G-BILL · метаданные выборки, общая пагинация выше |
| `elwark.folio.admin.v1.ListPricesResponse.page_size` | [4](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/catalog_service.proto#L64) | `int32` | `S` | `BL` | G-BILL · метаданные выборки, общая пагинация выше |

#### `elwark.folio.admin.v1.GetPriceRequest`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/catalog_service.proto#L67). Получатели по RPC: `BL`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.GetPriceRequest.price_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/catalog_service.proto#L68) | `elwark.common.v1.ResourceId` | `M` | `BL` | G-BILL · правило вложенного типа |

#### `elwark.folio.admin.v1.GetPriceResponse`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/catalog_service.proto#L71). Получатели по RPC: `BL`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.GetPriceResponse.price` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/catalog_service.proto#L72) | `elwark.folio.admin.v1.Price` | `M` | `BL` | G-BILL · правило вложенного типа |

#### `elwark.folio.admin.v1.CreatePriceRequest`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/catalog_service.proto#L75). Получатели по RPC: `BL`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.CreatePriceRequest.product_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/catalog_service.proto#L76) | `string` | `S` | `BL` | G-BILL |
| `elwark.folio.admin.v1.CreatePriceRequest.currency` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/catalog_service.proto#L77) | `string` | `S` | `BL` | G-BILL |
| `elwark.folio.admin.v1.CreatePriceRequest.amount_minor` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/catalog_service.proto#L78) | `int64` | `S` | `BL` | G-BILL |
| `elwark.folio.admin.v1.CreatePriceRequest.seats` | [4](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/catalog_service.proto#L79) | `int32` | `S` | `BL` | G-BILL |
| `elwark.folio.admin.v1.CreatePriceRequest.provider_mappings` | [5](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/catalog_service.proto#L80) | `repeated elwark.folio.admin.v1.ProviderPriceMapping` | `R` | `BL` | G-BILL · правило вложенного типа |
| `elwark.folio.admin.v1.CreatePriceRequest.mutation` | [6](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/catalog_service.proto#L81) | `elwark.common.v1.MutationContext` | `M` | `BL` | G-BILL · правило вложенного типа |

#### `elwark.folio.admin.v1.CreatePriceResponse`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/catalog_service.proto#L84). Получатели по RPC: `BL`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.CreatePriceResponse.price` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/catalog_service.proto#L85) | `elwark.folio.admin.v1.Price` | `M` | `BL` | G-BILL · правило вложенного типа |

#### `elwark.folio.admin.v1.UpdatePriceRequest`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/catalog_service.proto#L88). Получатели по RPC: `BL`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.UpdatePriceRequest.price_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/catalog_service.proto#L89) | `elwark.common.v1.ResourceId` | `M` | `BL` | G-BILL · правило вложенного типа |
| `elwark.folio.admin.v1.UpdatePriceRequest.active` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/catalog_service.proto#L90) | `bool` | `S` | `BL` | G-BILL |
| `elwark.folio.admin.v1.UpdatePriceRequest.mutation` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/catalog_service.proto#L91) | `elwark.common.v1.MutationContext` | `M` | `BL` | G-BILL · правило вложенного типа |

#### `elwark.folio.admin.v1.UpdatePriceResponse`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/catalog_service.proto#L94). Получатели по RPC: `BL`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.UpdatePriceResponse.price` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/catalog_service.proto#L95) | `elwark.folio.admin.v1.Price` | `M` | `BL` | G-BILL · правило вложенного типа |

#### `elwark.folio.admin.v1.DeletePriceRequest`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/catalog_service.proto#L98). Получатели по RPC: `BL`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.DeletePriceRequest.price_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/catalog_service.proto#L99) | `elwark.common.v1.ResourceId` | `M` | `BL` | G-BILL · правило вложенного типа |
| `elwark.folio.admin.v1.DeletePriceRequest.mutation` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/catalog_service.proto#L100) | `elwark.common.v1.MutationContext` | `M` | `BL` | G-BILL · правило вложенного типа |

#### `elwark.folio.admin.v1.DeletePriceResponse`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/catalog_service.proto#L103). Получатели по RPC: `BL`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.DeletePriceResponse.receipt` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/catalog_service.proto#L104) | `elwark.common.v1.MutationReceipt` | `M` | `BL` | G-BILL · правило вложенного типа |
### `elwark/folio/admin/v1/commerce_service.proto`

[Исходник](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/commerce_service.proto).

#### `elwark.folio.admin.v1.ListOrdersRequest`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/commerce_service.proto#L18). Получатели по RPC: `BL`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.ListOrdersRequest.page` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/commerce_service.proto#L19) | `elwark.common.v1.PageRequest` | `M` | `BL` | G-BILL · правило вложенного типа |
| `elwark.folio.admin.v1.ListOrdersRequest.status` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/commerce_service.proto#L20) | `optional string` | `O` | `BL` | G-BILL |
| `elwark.folio.admin.v1.ListOrdersRequest.currency` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/commerce_service.proto#L21) | `optional string` | `O` | `BL` | G-BILL |
| `elwark.folio.admin.v1.ListOrdersRequest.account_id` | [4](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/commerce_service.proto#L22) | `optional elwark.common.v1.AccountId` | `M` | `BL` | G-BILL · правило вложенного типа |

#### `elwark.folio.admin.v1.ListOrdersResponse`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/commerce_service.proto#L25). Получатели по RPC: `BL`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.ListOrdersResponse.items` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/commerce_service.proto#L26) | `repeated elwark.folio.admin.v1.OrderSummary` | `R` | `BL` | G-BILL · правило вложенного типа |
| `elwark.folio.admin.v1.ListOrdersResponse.total` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/commerce_service.proto#L27) | `int64` | `S` | `BL` | G-BILL · метаданные выборки, общая пагинация выше |
| `elwark.folio.admin.v1.ListOrdersResponse.page` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/commerce_service.proto#L28) | `int32` | `S` | `BL` | G-BILL · метаданные выборки, общая пагинация выше |
| `elwark.folio.admin.v1.ListOrdersResponse.page_size` | [4](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/commerce_service.proto#L29) | `int32` | `S` | `BL` | G-BILL · метаданные выборки, общая пагинация выше |
| `elwark.folio.admin.v1.ListOrdersResponse.totals` | [5](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/commerce_service.proto#L30) | `repeated elwark.folio.admin.v1.CurrencyTotal` | `R` | `BL` | G-BILL · правило вложенного типа |

#### `elwark.folio.admin.v1.GetOrderRequest`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/commerce_service.proto#L33). Получатели по RPC: `BL`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.GetOrderRequest.order_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/commerce_service.proto#L34) | `elwark.common.v1.ResourceId` | `M` | `BL` | G-BILL · правило вложенного типа |

#### `elwark.folio.admin.v1.GetOrderResponse`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/commerce_service.proto#L37). Получатели по RPC: `BL`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.GetOrderResponse.order` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/commerce_service.proto#L38) | `elwark.folio.admin.v1.OrderDetails` | `M` | `BL` | G-BILL · правило вложенного типа |

#### `elwark.folio.admin.v1.ListPaymentEventsRequest`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/commerce_service.proto#L41). Получатели по RPC: `BL`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.ListPaymentEventsRequest.page` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/commerce_service.proto#L42) | `elwark.common.v1.PageRequest` | `M` | `BL` | G-BILL · правило вложенного типа |
| `elwark.folio.admin.v1.ListPaymentEventsRequest.provider_id` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/commerce_service.proto#L43) | `optional string` | `O` | `BL` | G-BILL |
| `elwark.folio.admin.v1.ListPaymentEventsRequest.status` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/commerce_service.proto#L44) | `optional string` | `O` | `BL` | G-BILL |

#### `elwark.folio.admin.v1.ListPaymentEventsResponse`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/commerce_service.proto#L47). Получатели по RPC: `BL`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.ListPaymentEventsResponse.items` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/commerce_service.proto#L48) | `repeated elwark.folio.admin.v1.PaymentEventSummary` | `R` | `BL` | G-BILL · правило вложенного типа |
| `elwark.folio.admin.v1.ListPaymentEventsResponse.total` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/commerce_service.proto#L49) | `int64` | `S` | `BL` | G-BILL · метаданные выборки, общая пагинация выше |
| `elwark.folio.admin.v1.ListPaymentEventsResponse.page` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/commerce_service.proto#L50) | `int32` | `S` | `BL` | G-BILL · метаданные выборки, общая пагинация выше |
| `elwark.folio.admin.v1.ListPaymentEventsResponse.page_size` | [4](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/commerce_service.proto#L51) | `int32` | `S` | `BL` | G-BILL · метаданные выборки, общая пагинация выше |

#### `elwark.folio.admin.v1.ListPaymentProvidersRequest`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/commerce_service.proto#L54). Получатели по RPC: `BL`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.ListPaymentProvidersRequest.page` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/commerce_service.proto#L55) | `elwark.common.v1.PageRequest` | `M` | `BL` | G-BILL · правило вложенного типа |

#### `elwark.folio.admin.v1.ListPaymentProvidersResponse`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/commerce_service.proto#L58). Получатели по RPC: `BL`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.ListPaymentProvidersResponse.items` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/commerce_service.proto#L59) | `repeated elwark.folio.admin.v1.PaymentProviderSummary` | `R` | `BL` | G-BILL · правило вложенного типа |
| `elwark.folio.admin.v1.ListPaymentProvidersResponse.total` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/commerce_service.proto#L60) | `int64` | `S` | `BL` | G-BILL · метаданные выборки, общая пагинация выше |
| `elwark.folio.admin.v1.ListPaymentProvidersResponse.page` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/commerce_service.proto#L61) | `int32` | `S` | `BL` | G-BILL · метаданные выборки, общая пагинация выше |
| `elwark.folio.admin.v1.ListPaymentProvidersResponse.page_size` | [4](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/commerce_service.proto#L62) | `int32` | `S` | `BL` | G-BILL · метаданные выборки, общая пагинация выше |

#### `elwark.folio.admin.v1.ListPaymentRoutingRulesRequest`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/commerce_service.proto#L65). Получатели по RPC: `BL`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.ListPaymentRoutingRulesRequest.page` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/commerce_service.proto#L66) | `elwark.common.v1.PageRequest` | `M` | `BL` | G-BILL · правило вложенного типа |

#### `elwark.folio.admin.v1.ListPaymentRoutingRulesResponse`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/commerce_service.proto#L69). Получатели по RPC: `BL`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.ListPaymentRoutingRulesResponse.items` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/commerce_service.proto#L70) | `repeated elwark.folio.admin.v1.RoutingRuleSummary` | `R` | `BL` | G-BILL · правило вложенного типа |
| `elwark.folio.admin.v1.ListPaymentRoutingRulesResponse.total` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/commerce_service.proto#L71) | `int64` | `S` | `BL` | G-BILL · метаданные выборки, общая пагинация выше |
| `elwark.folio.admin.v1.ListPaymentRoutingRulesResponse.page` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/commerce_service.proto#L72) | `int32` | `S` | `BL` | G-BILL · метаданные выборки, общая пагинация выше |
| `elwark.folio.admin.v1.ListPaymentRoutingRulesResponse.page_size` | [4](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/commerce_service.proto#L73) | `int32` | `S` | `BL` | G-BILL · метаданные выборки, общая пагинация выше |
### `elwark/folio/admin/v1/feature_flag_service.proto`

[Исходник](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/feature_flag_service.proto).

#### `elwark.folio.admin.v1.ListFlagsRequest`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/feature_flag_service.proto#L19). Получатели по RPC: `FO`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.ListFlagsRequest.page` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/feature_flag_service.proto#L20) | `elwark.common.v1.PageRequest` | `M` | `FO` | G-FOLIO · правило вложенного типа |
| `elwark.folio.admin.v1.ListFlagsRequest.product_id` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/feature_flag_service.proto#L21) | `optional string` | `O` | `FO` | G-FOLIO |

#### `elwark.folio.admin.v1.ListFlagsResponse`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/feature_flag_service.proto#L24). Получатели по RPC: `BA`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.ListFlagsResponse.items` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/feature_flag_service.proto#L25) | `repeated elwark.folio.admin.v1.FeatureFlag` | `R` | `BA` | G-FOLIO · правило вложенного типа |
| `elwark.folio.admin.v1.ListFlagsResponse.total` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/feature_flag_service.proto#L26) | `int64` | `S` | `BA` | G-FOLIO · метаданные выборки, общая пагинация выше |
| `elwark.folio.admin.v1.ListFlagsResponse.page` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/feature_flag_service.proto#L27) | `int32` | `S` | `BA` | G-FOLIO · метаданные выборки, общая пагинация выше |
| `elwark.folio.admin.v1.ListFlagsResponse.page_size` | [4](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/feature_flag_service.proto#L28) | `int32` | `S` | `BA` | G-FOLIO · метаданные выборки, общая пагинация выше |

#### `elwark.folio.admin.v1.GetFlagRequest`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/feature_flag_service.proto#L31). Получатели по RPC: `FO`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.GetFlagRequest.flag_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/feature_flag_service.proto#L32) | `string` | `S` | `FO` | G-FOLIO |

#### `elwark.folio.admin.v1.GetFlagResponse`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/feature_flag_service.proto#L35). Получатели по RPC: `BA`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.GetFlagResponse.flag` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/feature_flag_service.proto#L36) | `elwark.folio.admin.v1.FeatureFlag` | `M` | `BA` | G-FOLIO · правило вложенного типа |

#### `elwark.folio.admin.v1.CreateFlagRequest`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/feature_flag_service.proto#L39). Получатели по RPC: `FO`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.CreateFlagRequest.flag_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/feature_flag_service.proto#L40) | `string` | `S` | `FO` | G-FOLIO |
| `elwark.folio.admin.v1.CreateFlagRequest.product_id` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/feature_flag_service.proto#L41) | `string` | `S` | `FO` | G-FOLIO |
| `elwark.folio.admin.v1.CreateFlagRequest.name` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/feature_flag_service.proto#L42) | `string` | `S` | `FO` | G-FOLIO |
| `elwark.folio.admin.v1.CreateFlagRequest.minimum_version` | [4](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/feature_flag_service.proto#L43) | `optional string` | `O` | `FO` | G-FOLIO |
| `elwark.folio.admin.v1.CreateFlagRequest.maximum_version` | [5](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/feature_flag_service.proto#L44) | `optional string` | `O` | `FO` | G-FOLIO |
| `elwark.folio.admin.v1.CreateFlagRequest.mutation` | [6](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/feature_flag_service.proto#L45) | `elwark.common.v1.MutationContext` | `M` | `FO` | G-FOLIO · правило вложенного типа |

#### `elwark.folio.admin.v1.CreateFlagResponse`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/feature_flag_service.proto#L48). Получатели по RPC: `BA`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.CreateFlagResponse.flag` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/feature_flag_service.proto#L49) | `elwark.folio.admin.v1.FeatureFlag` | `M` | `BA` | G-FOLIO · правило вложенного типа |

#### `elwark.folio.admin.v1.UpdateFlagRequest`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/feature_flag_service.proto#L52). Получатели по RPC: `FO`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.UpdateFlagRequest.flag_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/feature_flag_service.proto#L53) | `string` | `S` | `FO` | G-FOLIO |
| `elwark.folio.admin.v1.UpdateFlagRequest.patch` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/feature_flag_service.proto#L54) | `elwark.folio.admin.v1.FeatureFlagPatch` | `M` | `FO` | G-FOLIO · правило вложенного типа |
| `elwark.folio.admin.v1.UpdateFlagRequest.fields` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/feature_flag_service.proto#L55) | `google.protobuf.FieldMask` | `M` | `FO` | G-FOLIO + G-BASE · whitelist typed patch |
| `elwark.folio.admin.v1.UpdateFlagRequest.mutation` | [4](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/feature_flag_service.proto#L56) | `elwark.common.v1.MutationContext` | `M` | `FO` | G-FOLIO · правило вложенного типа |

#### `elwark.folio.admin.v1.UpdateFlagResponse`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/feature_flag_service.proto#L59). Получатели по RPC: `BA`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.UpdateFlagResponse.flag` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/feature_flag_service.proto#L60) | `elwark.folio.admin.v1.FeatureFlag` | `M` | `BA` | G-FOLIO · правило вложенного типа |

#### `elwark.folio.admin.v1.DeleteFlagRequest`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/feature_flag_service.proto#L63). Получатели по RPC: `FO`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.DeleteFlagRequest.flag_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/feature_flag_service.proto#L64) | `string` | `S` | `FO` | G-FOLIO |
| `elwark.folio.admin.v1.DeleteFlagRequest.mutation` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/feature_flag_service.proto#L65) | `elwark.common.v1.MutationContext` | `M` | `FO` | G-FOLIO · правило вложенного типа |

#### `elwark.folio.admin.v1.DeleteFlagResponse`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/feature_flag_service.proto#L68). Получатели по RPC: `BA`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.DeleteFlagResponse.receipt` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/feature_flag_service.proto#L69) | `elwark.common.v1.MutationReceipt` | `M` | `BA` | G-FOLIO · правило вложенного типа |
### `elwark/folio/admin/v1/license_group_service.proto`

[Исходник](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_group_service.proto).

#### `elwark.folio.admin.v1.ListGroupsRequest`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_group_service.proto#L19). Получатели по RPC: `FO`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.ListGroupsRequest.page` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_group_service.proto#L20) | `elwark.common.v1.PageRequest` | `M` | `FO` | G-FOLIO · правило вложенного типа |
| `elwark.folio.admin.v1.ListGroupsRequest.product_id` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_group_service.proto#L21) | `optional string` | `O` | `FO` | G-FOLIO |

#### `elwark.folio.admin.v1.ListGroupsResponse`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_group_service.proto#L24). Получатели по RPC: `BA`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.ListGroupsResponse.items` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_group_service.proto#L25) | `repeated elwark.folio.admin.v1.LicenseGroup` | `R` | `BA` | G-FOLIO · правило вложенного типа |
| `elwark.folio.admin.v1.ListGroupsResponse.total` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_group_service.proto#L26) | `int64` | `S` | `BA` | G-FOLIO · метаданные выборки, общая пагинация выше |
| `elwark.folio.admin.v1.ListGroupsResponse.page` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_group_service.proto#L27) | `int32` | `S` | `BA` | G-FOLIO · метаданные выборки, общая пагинация выше |
| `elwark.folio.admin.v1.ListGroupsResponse.page_size` | [4](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_group_service.proto#L28) | `int32` | `S` | `BA` | G-FOLIO · метаданные выборки, общая пагинация выше |

#### `elwark.folio.admin.v1.GetGroupRequest`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_group_service.proto#L31). Получатели по RPC: `FO`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.GetGroupRequest.group_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_group_service.proto#L32) | `elwark.common.v1.ResourceId` | `M` | `FO` | G-FOLIO · правило вложенного типа |

#### `elwark.folio.admin.v1.GetGroupResponse`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_group_service.proto#L35). Получатели по RPC: `BA`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.GetGroupResponse.group` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_group_service.proto#L36) | `elwark.folio.admin.v1.LicenseGroup` | `M` | `BA` | G-FOLIO · правило вложенного типа |

#### `elwark.folio.admin.v1.CreateGroupRequest`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_group_service.proto#L39). Получатели по RPC: `FO`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.CreateGroupRequest.product_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_group_service.proto#L40) | `string` | `S` | `FO` | G-FOLIO |
| `elwark.folio.admin.v1.CreateGroupRequest.name` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_group_service.proto#L41) | `string` | `S` | `FO` | G-FOLIO |
| `elwark.folio.admin.v1.CreateGroupRequest.mutation` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_group_service.proto#L42) | `elwark.common.v1.MutationContext` | `M` | `FO` | G-FOLIO · правило вложенного типа |

#### `elwark.folio.admin.v1.CreateGroupResponse`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_group_service.proto#L45). Получатели по RPC: `BA`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.CreateGroupResponse.group` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_group_service.proto#L46) | `elwark.folio.admin.v1.LicenseGroup` | `M` | `BA` | G-FOLIO · правило вложенного типа |

#### `elwark.folio.admin.v1.UpdateGroupRequest`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_group_service.proto#L49). Получатели по RPC: `FO`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.UpdateGroupRequest.group_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_group_service.proto#L50) | `elwark.common.v1.ResourceId` | `M` | `FO` | G-FOLIO · правило вложенного типа |
| `elwark.folio.admin.v1.UpdateGroupRequest.name` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_group_service.proto#L51) | `string` | `S` | `FO` | G-FOLIO |
| `elwark.folio.admin.v1.UpdateGroupRequest.rules` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_group_service.proto#L52) | `repeated elwark.folio.admin.v1.GroupRule` | `R` | `FO` | G-FOLIO · правило вложенного типа |
| `elwark.folio.admin.v1.UpdateGroupRequest.fields` | [4](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_group_service.proto#L53) | `google.protobuf.FieldMask` | `M` | `FO` | G-FOLIO + G-BASE · whitelist typed patch |
| `elwark.folio.admin.v1.UpdateGroupRequest.mutation` | [5](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_group_service.proto#L54) | `elwark.common.v1.MutationContext` | `M` | `FO` | G-FOLIO · правило вложенного типа |

#### `elwark.folio.admin.v1.UpdateGroupResponse`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_group_service.proto#L57). Получатели по RPC: `BA`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.UpdateGroupResponse.group` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_group_service.proto#L58) | `elwark.folio.admin.v1.LicenseGroup` | `M` | `BA` | G-FOLIO · правило вложенного типа |

#### `elwark.folio.admin.v1.DeleteGroupRequest`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_group_service.proto#L61). Получатели по RPC: `FO`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.DeleteGroupRequest.group_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_group_service.proto#L62) | `elwark.common.v1.ResourceId` | `M` | `FO` | G-FOLIO · правило вложенного типа |
| `elwark.folio.admin.v1.DeleteGroupRequest.mutation` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_group_service.proto#L63) | `elwark.common.v1.MutationContext` | `M` | `FO` | G-FOLIO · правило вложенного типа |

#### `elwark.folio.admin.v1.DeleteGroupResponse`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_group_service.proto#L66). Получатели по RPC: `BA`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.DeleteGroupResponse.receipt` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_group_service.proto#L67) | `elwark.common.v1.MutationReceipt` | `M` | `BA` | G-FOLIO · правило вложенного типа |
### `elwark/folio/admin/v1/license_service.proto`

[Исходник](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_service.proto).

#### `elwark.folio.admin.v1.ListLicensesRequest`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_service.proto#L24). Получатели по RPC: `FO`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.ListLicensesRequest.page` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_service.proto#L25) | `elwark.common.v1.PageRequest` | `M` | `FO` | G-FOLIO · правило вложенного типа |
| `elwark.folio.admin.v1.ListLicensesRequest.status` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_service.proto#L26) | `optional string` | `O` | `FO` | G-FOLIO |
| `elwark.folio.admin.v1.ListLicensesRequest.source` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_service.proto#L27) | `optional string` | `O` | `FO` | G-FOLIO |
| `elwark.folio.admin.v1.ListLicensesRequest.account_id` | [4](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_service.proto#L28) | `optional elwark.common.v1.AccountId` | `M` | `FO` | G-FOLIO · правило вложенного типа |

#### `elwark.folio.admin.v1.ListLicensesResponse`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_service.proto#L31). Получатели по RPC: `BA`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.ListLicensesResponse.items` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_service.proto#L32) | `repeated elwark.folio.admin.v1.LicenseSummary` | `R` | `BA` | G-FOLIO · правило вложенного типа |
| `elwark.folio.admin.v1.ListLicensesResponse.total` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_service.proto#L33) | `int64` | `S` | `BA` | G-FOLIO · метаданные выборки, общая пагинация выше |
| `elwark.folio.admin.v1.ListLicensesResponse.page` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_service.proto#L34) | `int32` | `S` | `BA` | G-FOLIO · метаданные выборки, общая пагинация выше |
| `elwark.folio.admin.v1.ListLicensesResponse.page_size` | [4](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_service.proto#L35) | `int32` | `S` | `BA` | G-FOLIO · метаданные выборки, общая пагинация выше |

#### `elwark.folio.admin.v1.GetLicenseRequest`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_service.proto#L38). Получатели по RPC: `FO`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.GetLicenseRequest.license_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_service.proto#L39) | `elwark.common.v1.ResourceId` | `M` | `FO` | G-FOLIO · правило вложенного типа |

#### `elwark.folio.admin.v1.GetLicenseResponse`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_service.proto#L42). Получатели по RPC: `BA`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.GetLicenseResponse.license` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_service.proto#L43) | `elwark.folio.admin.v1.LicenseDetails` | `M` | `BA` | G-FOLIO · правило вложенного типа |

#### `elwark.folio.admin.v1.IssueGiftRequest`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_service.proto#L46). Получатели по RPC: `FO`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.IssueGiftRequest.recipient_account_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_service.proto#L47) | `elwark.common.v1.AccountId` | `M` | `FO` | На M08 Folio сверяет зарегистрированный AccountId через Identity AccountRead и идемпотентно создаёт локальный аккаунт. До M08 CLI требует уже существующий локальный аккаунт. Проверка существования не следует из protobuf presence. |
| `elwark.folio.admin.v1.IssueGiftRequest.product_id` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_service.proto#L48) | `string` | `S` | `FO` | G-FOLIO |
| `elwark.folio.admin.v1.IssueGiftRequest.major_version` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_service.proto#L49) | `int32` | `S` | `FO` | G-FOLIO |
| `elwark.folio.admin.v1.IssueGiftRequest.seats` | [4](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_service.proto#L50) | `optional int32` | `O` | `FO` | G-FOLIO |
| `elwark.folio.admin.v1.IssueGiftRequest.mutation` | [5](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_service.proto#L51) | `elwark.common.v1.MutationContext` | `M` | `FO` | G-FOLIO · правило вложенного типа |

#### `elwark.folio.admin.v1.IssueGiftResponse`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_service.proto#L54). Получатели по RPC: `BA`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.IssueGiftResponse.license` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_service.proto#L55) | `elwark.folio.admin.v1.LicenseSummary` | `M` | `BA` | G-FOLIO · правило вложенного типа |

#### `elwark.folio.admin.v1.RevokeLicenseRequest`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_service.proto#L58). Получатели по RPC: `FO`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.RevokeLicenseRequest.license_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_service.proto#L59) | `elwark.common.v1.ResourceId` | `M` | `FO` | G-FOLIO · правило вложенного типа |
| `elwark.folio.admin.v1.RevokeLicenseRequest.mutation` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_service.proto#L60) | `elwark.common.v1.MutationContext` | `M` | `FO` | G-FOLIO · правило вложенного типа |

#### `elwark.folio.admin.v1.RevokeLicenseResponse`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_service.proto#L63). Получатели по RPC: `BA`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.RevokeLicenseResponse.license` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_service.proto#L64) | `elwark.folio.admin.v1.LicenseSummary` | `M` | `BA` | G-FOLIO · правило вложенного типа |

#### `elwark.folio.admin.v1.AssignLicenseGroupRequest`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_service.proto#L67). Получатели по RPC: `FO`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.AssignLicenseGroupRequest.license_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_service.proto#L68) | `elwark.common.v1.ResourceId` | `M` | `FO` | G-FOLIO · правило вложенного типа |
| `elwark.folio.admin.v1.AssignLicenseGroupRequest.group_id` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_service.proto#L69) | `elwark.common.v1.ResourceId` | `M` | `FO` | G-FOLIO · правило вложенного типа |
| `elwark.folio.admin.v1.AssignLicenseGroupRequest.mutation` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_service.proto#L70) | `elwark.common.v1.MutationContext` | `M` | `FO` | G-FOLIO · правило вложенного типа |

#### `elwark.folio.admin.v1.AssignLicenseGroupResponse`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_service.proto#L73). Получатели по RPC: `BA`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.AssignLicenseGroupResponse.license` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_service.proto#L74) | `elwark.folio.admin.v1.LicenseSummary` | `M` | `BA` | G-FOLIO · правило вложенного типа |

#### `elwark.folio.admin.v1.ListFeatureOverridesRequest`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_service.proto#L77). Получатели по RPC: `FO`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.ListFeatureOverridesRequest.license_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_service.proto#L78) | `elwark.common.v1.ResourceId` | `M` | `FO` | G-FOLIO · правило вложенного типа |
| `elwark.folio.admin.v1.ListFeatureOverridesRequest.page` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_service.proto#L79) | `elwark.common.v1.PageRequest` | `M` | `FO` | G-FOLIO · правило вложенного типа |

#### `elwark.folio.admin.v1.ListFeatureOverridesResponse`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_service.proto#L82). Получатели по RPC: `BA`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.ListFeatureOverridesResponse.items` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_service.proto#L83) | `repeated elwark.folio.admin.v1.FeatureOverride` | `R` | `BA` | G-FOLIO · правило вложенного типа |
| `elwark.folio.admin.v1.ListFeatureOverridesResponse.total` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_service.proto#L84) | `int64` | `S` | `BA` | G-FOLIO · метаданные выборки, общая пагинация выше |
| `elwark.folio.admin.v1.ListFeatureOverridesResponse.page` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_service.proto#L85) | `int32` | `S` | `BA` | G-FOLIO · метаданные выборки, общая пагинация выше |
| `elwark.folio.admin.v1.ListFeatureOverridesResponse.page_size` | [4](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_service.proto#L86) | `int32` | `S` | `BA` | G-FOLIO · метаданные выборки, общая пагинация выше |

#### `elwark.folio.admin.v1.SetFeatureOverrideRequest`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_service.proto#L89). Получатели по RPC: `FO`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.SetFeatureOverrideRequest.license_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_service.proto#L90) | `elwark.common.v1.ResourceId` | `M` | `FO` | G-FOLIO · правило вложенного типа |
| `elwark.folio.admin.v1.SetFeatureOverrideRequest.override` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_service.proto#L91) | `elwark.folio.admin.v1.FeatureOverride` | `M` | `FO` | G-FOLIO · правило вложенного типа |
| `elwark.folio.admin.v1.SetFeatureOverrideRequest.mutation` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_service.proto#L92) | `elwark.common.v1.MutationContext` | `M` | `FO` | G-FOLIO · правило вложенного типа |

#### `elwark.folio.admin.v1.SetFeatureOverrideResponse`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_service.proto#L95). Получатели по RPC: `BA`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.SetFeatureOverrideResponse.override` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_service.proto#L96) | `elwark.folio.admin.v1.FeatureOverride` | `M` | `BA` | G-FOLIO · правило вложенного типа |

#### `elwark.folio.admin.v1.ClearFeatureOverrideRequest`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_service.proto#L99). Получатели по RPC: `FO`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.ClearFeatureOverrideRequest.license_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_service.proto#L100) | `elwark.common.v1.ResourceId` | `M` | `FO` | G-FOLIO · правило вложенного типа |
| `elwark.folio.admin.v1.ClearFeatureOverrideRequest.flag_id` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_service.proto#L101) | `string` | `S` | `FO` | G-FOLIO |
| `elwark.folio.admin.v1.ClearFeatureOverrideRequest.mutation` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_service.proto#L102) | `elwark.common.v1.MutationContext` | `M` | `FO` | G-FOLIO · правило вложенного типа |

#### `elwark.folio.admin.v1.ClearFeatureOverrideResponse`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_service.proto#L105). Получатели по RPC: `BA`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.ClearFeatureOverrideResponse.receipt` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_service.proto#L106) | `elwark.common.v1.MutationReceipt` | `M` | `BA` | G-FOLIO · правило вложенного типа |

#### `elwark.folio.admin.v1.PreviewFeatureAccessRequest`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_service.proto#L109). Получатели по RPC: `FO`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.PreviewFeatureAccessRequest.license_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_service.proto#L110) | `elwark.common.v1.ResourceId` | `M` | `FO` | G-FOLIO · правило вложенного типа |
| `elwark.folio.admin.v1.PreviewFeatureAccessRequest.registered_build_id` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_service.proto#L111) | `elwark.common.v1.ResourceId` | `M` | `FO` | G-FOLIO · правило вложенного типа |

#### `elwark.folio.admin.v1.PreviewFeatureAccessResponse`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_service.proto#L114). Получатели по RPC: `BA`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.PreviewFeatureAccessResponse.effective_features` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_service.proto#L115) | `repeated elwark.folio.admin.v1.FeatureOverride` | `R` | `BA` | G-FOLIO · правило вложенного типа |

#### `elwark.folio.admin.v1.ListDeviceActivationsRequest`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_service.proto#L118). Получатели по RPC: `FO`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.ListDeviceActivationsRequest.license_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_service.proto#L119) | `elwark.common.v1.ResourceId` | `M` | `FO` | G-FOLIO · правило вложенного типа |
| `elwark.folio.admin.v1.ListDeviceActivationsRequest.page` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_service.proto#L120) | `elwark.common.v1.PageRequest` | `M` | `FO` | G-FOLIO · правило вложенного типа |

#### `elwark.folio.admin.v1.ListDeviceActivationsResponse`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_service.proto#L123). Получатели по RPC: `BA`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.ListDeviceActivationsResponse.items` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_service.proto#L124) | `repeated elwark.folio.admin.v1.DeviceActivationSummary` | `R` | `BA` | G-FOLIO · правило вложенного типа |
| `elwark.folio.admin.v1.ListDeviceActivationsResponse.total` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_service.proto#L125) | `int64` | `S` | `BA` | G-FOLIO · метаданные выборки, общая пагинация выше |
| `elwark.folio.admin.v1.ListDeviceActivationsResponse.page` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_service.proto#L126) | `int32` | `S` | `BA` | G-FOLIO · метаданные выборки, общая пагинация выше |
| `elwark.folio.admin.v1.ListDeviceActivationsResponse.page_size` | [4](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_service.proto#L127) | `int32` | `S` | `BA` | G-FOLIO · метаданные выборки, общая пагинация выше |

#### `elwark.folio.admin.v1.ListValidationEventsRequest`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_service.proto#L130). Получатели по RPC: `FO`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.ListValidationEventsRequest.license_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_service.proto#L131) | `elwark.common.v1.ResourceId` | `M` | `FO` | Черновая история проверок. Заменить выдачей безопасных метаданных устройства лицензии на K1.1/G-FOLIO. |
| `elwark.folio.admin.v1.ListValidationEventsRequest.page` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_service.proto#L132) | `elwark.common.v1.PageRequest` | `M` | `FO` | Черновая история проверок. Заменить выдачей безопасных метаданных устройства лицензии на K1.1/G-FOLIO. |

#### `elwark.folio.admin.v1.ListValidationEventsResponse`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_service.proto#L135). Получатели по RPC: `BA`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.ListValidationEventsResponse.items` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_service.proto#L136) | `repeated elwark.folio.admin.v1.ValidationSummary` | `R` | `BA` | Черновая история проверок. Заменить выдачей безопасных метаданных устройства лицензии на K1.1/G-FOLIO. |
| `elwark.folio.admin.v1.ListValidationEventsResponse.total` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_service.proto#L137) | `int64` | `S` | `BA` | Черновая история проверок. Заменить выдачей безопасных метаданных устройства лицензии на K1.1/G-FOLIO. |
| `elwark.folio.admin.v1.ListValidationEventsResponse.page` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_service.proto#L138) | `int32` | `S` | `BA` | Черновая история проверок. Заменить выдачей безопасных метаданных устройства лицензии на K1.1/G-FOLIO. |
| `elwark.folio.admin.v1.ListValidationEventsResponse.page_size` | [4](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_service.proto#L139) | `int32` | `S` | `BA` | Черновая история проверок. Заменить выдачей безопасных метаданных устройства лицензии на K1.1/G-FOLIO. |
### `elwark/folio/admin/v1/models.proto`

[Исходник](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto).

#### `elwark.folio.admin.v1.LicenseSummary`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L10). Получатели по RPC: `BA`, `PA`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.LicenseSummary.license_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L11) | `elwark.common.v1.ResourceId` | `M` | `BA`, `PA` | G-FOLIO · правило вложенного типа |
| `elwark.folio.admin.v1.LicenseSummary.account_id` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L12) | `elwark.common.v1.AccountId` | `M` | `BA`, `PA` | AccountId владельца лицензии в целевой модели. Текущий Folio использует UUID; строки не сопоставляются по email. |
| `elwark.folio.admin.v1.LicenseSummary.product_id` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L13) | `string` | `S` | `BA`, `PA` | G-FOLIO |
| `elwark.folio.admin.v1.LicenseSummary.major_version` | [4](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L14) | `int32` | `S` | `BA`, `PA` | G-FOLIO |
| `elwark.folio.admin.v1.LicenseSummary.seats` | [5](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L15) | `int32` | `S` | `BA`, `PA` | G-FOLIO |
| `elwark.folio.admin.v1.LicenseSummary.status` | [6](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L16) | `string` | `S` | `BA`, `PA` | G-FOLIO |
| `elwark.folio.admin.v1.LicenseSummary.source` | [7](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L17) | `string` | `S` | `BA`, `PA` | G-FOLIO |
| `elwark.folio.admin.v1.LicenseSummary.group_id` | [8](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L18) | `elwark.common.v1.ResourceId` | `M` | `BA`, `PA` | G-FOLIO · правило вложенного типа |
| `elwark.folio.admin.v1.LicenseSummary.issued_at` | [9](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L19) | `google.protobuf.Timestamp` | `M` | `BA`, `PA` | G-FOLIO |
| `elwark.folio.admin.v1.LicenseSummary.revision` | [10](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L20) | `int64` | `S` | `BA`, `PA` | G-FOLIO |

#### `elwark.folio.admin.v1.FeatureOverride`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L22). Получатели по RPC: `BA`, `FO`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.FeatureOverride.flag_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L23) | `string` | `S` | `BA`, `FO` | G-FOLIO |
| `elwark.folio.admin.v1.FeatureOverride.enabled` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L24) | `bool` | `S` | `BA`, `FO` | G-FOLIO |
| `elwark.folio.admin.v1.FeatureOverride.minimum_version` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L25) | `optional string` | `O` | `BA`, `FO` | G-FOLIO |
| `elwark.folio.admin.v1.FeatureOverride.maximum_version` | [4](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L26) | `optional string` | `O` | `BA`, `FO` | G-FOLIO |

#### `elwark.folio.admin.v1.DeviceActivationSummary`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L28). Получатели по RPC: `BA`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.DeviceActivationSummary.activation_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L29) | `elwark.common.v1.ResourceId` | `M` | `BA` | G-FOLIO · правило вложенного типа |
| `elwark.folio.admin.v1.DeviceActivationSummary.machine_label` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L30) | `string` | `S` | `BA` | Метаданные устройства; допустимость ярлыка в безопасном admin view — G-FOLIO. Данные ключа устройства исключены. |
| `elwark.folio.admin.v1.DeviceActivationSummary.activated_at` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L31) | `google.protobuf.Timestamp` | `M` | `BA` | G-FOLIO |
| `elwark.folio.admin.v1.DeviceActivationSummary.last_seen_at` | [4](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L32) | `google.protobuf.Timestamp` | `M` | `BA` | G-FOLIO |
| `elwark.folio.admin.v1.DeviceActivationSummary.active` | [5](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L33) | `bool` | `S` | `BA` | G-FOLIO |

#### `elwark.folio.admin.v1.ValidationSummary`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L35). Получатели по RPC: `BA`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.ValidationSummary.validation_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L36) | `elwark.common.v1.ResourceId` | `M` | `BA` | Черновая история проверок. Заменить выдачей безопасных метаданных устройства лицензии на K1.1/G-FOLIO. |
| `elwark.folio.admin.v1.ValidationSummary.occurred_at` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L37) | `google.protobuf.Timestamp` | `M` | `BA` | Черновая история проверок. Заменить выдачей безопасных метаданных устройства лицензии на K1.1/G-FOLIO. |
| `elwark.folio.admin.v1.ValidationSummary.version` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L38) | `string` | `S` | `BA` | Черновая история проверок. Заменить выдачей безопасных метаданных устройства лицензии на K1.1/G-FOLIO. |
| `elwark.folio.admin.v1.ValidationSummary.outcome` | [4](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L39) | `string` | `S` | `BA` | Черновая история проверок. Заменить выдачей безопасных метаданных устройства лицензии на K1.1/G-FOLIO. |

#### `elwark.folio.admin.v1.LicenseDetails`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L41). Получатели по RPC: `BA`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.LicenseDetails.license` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L42) | `elwark.folio.admin.v1.LicenseSummary` | `M` | `BA` | G-FOLIO · правило вложенного типа |
| `elwark.folio.admin.v1.LicenseDetails.activation_count` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L43) | `int64` | `S` | `BA` | G-FOLIO |
| `elwark.folio.admin.v1.LicenseDetails.validation_count` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L44) | `int64` | `S` | `BA` | G-FOLIO |
| `elwark.folio.admin.v1.LicenseDetails.feature_overrides` | [4](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L45) | `repeated elwark.folio.admin.v1.FeatureOverride` | `R` | `BA` | G-FOLIO · правило вложенного типа |

#### `elwark.folio.admin.v1.GroupRule`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L47). Получатели по RPC: `BA`, `FO`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.GroupRule.flag_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L48) | `string` | `S` | `BA`, `FO` | G-FOLIO |
| `elwark.folio.admin.v1.GroupRule.enabled` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L49) | `bool` | `S` | `BA`, `FO` | G-FOLIO |
| `elwark.folio.admin.v1.GroupRule.minimum_version` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L50) | `optional string` | `O` | `BA`, `FO` | G-FOLIO |
| `elwark.folio.admin.v1.GroupRule.maximum_version` | [4](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L51) | `optional string` | `O` | `BA`, `FO` | G-FOLIO |

#### `elwark.folio.admin.v1.LicenseGroup`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L53). Получатели по RPC: `BA`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.LicenseGroup.group_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L54) | `elwark.common.v1.ResourceId` | `M` | `BA` | G-FOLIO · правило вложенного типа |
| `elwark.folio.admin.v1.LicenseGroup.product_id` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L55) | `string` | `S` | `BA` | G-FOLIO |
| `elwark.folio.admin.v1.LicenseGroup.name` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L56) | `string` | `S` | `BA` | G-FOLIO |
| `elwark.folio.admin.v1.LicenseGroup.rules` | [4](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L57) | `repeated elwark.folio.admin.v1.GroupRule` | `R` | `BA` | G-FOLIO · правило вложенного типа |
| `elwark.folio.admin.v1.LicenseGroup.is_default` | [5](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L58) | `bool` | `S` | `BA` | G-FOLIO |
| `elwark.folio.admin.v1.LicenseGroup.revision` | [6](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L59) | `int64` | `S` | `BA` | G-FOLIO |

#### `elwark.folio.admin.v1.OrderSummary`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L61). Получатели по RPC: `BL`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.OrderSummary.order_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L62) | `elwark.common.v1.ResourceId` | `M` | `BL` | G-BILL · правило вложенного типа |
| `elwark.folio.admin.v1.OrderSummary.account_id` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L63) | `elwark.common.v1.AccountId` | `M` | `BL` | G-BILL · правило вложенного типа |
| `elwark.folio.admin.v1.OrderSummary.currency` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L64) | `string` | `S` | `BL` | G-BILL |
| `elwark.folio.admin.v1.OrderSummary.amount_minor` | [4](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L65) | `int64` | `S` | `BL` | G-BILL |
| `elwark.folio.admin.v1.OrderSummary.status` | [5](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L66) | `string` | `S` | `BL` | G-BILL |
| `elwark.folio.admin.v1.OrderSummary.provider_id` | [6](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L67) | `string` | `S` | `BL` | G-BILL |
| `elwark.folio.admin.v1.OrderSummary.provider_order_id` | [7](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L68) | `optional string` | `O` | `BL` | G-BILL |
| `elwark.folio.admin.v1.OrderSummary.license_id` | [8](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L69) | `elwark.common.v1.ResourceId` | `M` | `BL` | G-BILL · правило вложенного типа |
| `elwark.folio.admin.v1.OrderSummary.created_at` | [9](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L70) | `google.protobuf.Timestamp` | `M` | `BL` | G-BILL |

#### `elwark.folio.admin.v1.PaymentEventSummary`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L72). Получатели по RPC: `BL`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.PaymentEventSummary.provider_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L73) | `string` | `S` | `BL` | G-BILL |
| `elwark.folio.admin.v1.PaymentEventSummary.provider_event_id` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L74) | `string` | `S` | `BL` | G-BILL |
| `elwark.folio.admin.v1.PaymentEventSummary.order_id` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L75) | `elwark.common.v1.ResourceId` | `M` | `BL` | G-BILL · правило вложенного типа |
| `elwark.folio.admin.v1.PaymentEventSummary.status` | [4](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L76) | `string` | `S` | `BL` | G-BILL |
| `elwark.folio.admin.v1.PaymentEventSummary.received_at` | [5](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L77) | `google.protobuf.Timestamp` | `M` | `BL` | G-BILL |
| `elwark.folio.admin.v1.PaymentEventSummary.processed_at` | [6](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L78) | `google.protobuf.Timestamp` | `M` | `BL` | G-BILL |

#### `elwark.folio.admin.v1.OrderDetails`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L80). Получатели по RPC: `BL`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.OrderDetails.order` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L81) | `elwark.folio.admin.v1.OrderSummary` | `M` | `BL` | G-BILL · правило вложенного типа |
| `elwark.folio.admin.v1.OrderDetails.events` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L82) | `repeated elwark.folio.admin.v1.PaymentEventSummary` | `R` | `BL` | G-BILL · правило вложенного типа |
| `elwark.folio.admin.v1.OrderDetails.quoted_item_id` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L83) | `optional string` | `O` | `BL` | G-BILL |

#### `elwark.folio.admin.v1.CurrencyTotal`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L85). Получатели по RPC: `BL`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.CurrencyTotal.currency` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L86) | `string` | `S` | `BL` | G-BILL |
| `elwark.folio.admin.v1.CurrencyTotal.status` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L87) | `string` | `S` | `BL` | G-BILL |
| `elwark.folio.admin.v1.CurrencyTotal.amount_minor` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L88) | `int64` | `S` | `BL` | G-BILL |
| `elwark.folio.admin.v1.CurrencyTotal.count` | [4](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L89) | `int64` | `S` | `BL` | G-BILL |

#### `elwark.folio.admin.v1.PaymentProviderSummary`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L91). Получатели по RPC: `BL`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.PaymentProviderSummary.provider_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L92) | `string` | `S` | `BL` | G-BILL |
| `elwark.folio.admin.v1.PaymentProviderSummary.enabled` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L93) | `bool` | `S` | `BL` | G-BILL |

#### `elwark.folio.admin.v1.RoutingRuleSummary`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L95). Получатели по RPC: `BL`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.RoutingRuleSummary.rule_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L96) | `elwark.common.v1.ResourceId` | `M` | `BL` | G-BILL · правило вложенного типа |
| `elwark.folio.admin.v1.RoutingRuleSummary.provider_id` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L97) | `string` | `S` | `BL` | G-BILL |
| `elwark.folio.admin.v1.RoutingRuleSummary.currency` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L98) | `string` | `S` | `BL` | G-BILL |
| `elwark.folio.admin.v1.RoutingRuleSummary.priority` | [4](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L99) | `int32` | `S` | `BL` | G-BILL |
| `elwark.folio.admin.v1.RoutingRuleSummary.weight` | [5](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L100) | `int32` | `S` | `BL` | G-BILL |
| `elwark.folio.admin.v1.RoutingRuleSummary.enabled` | [6](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L101) | `bool` | `S` | `BL` | G-BILL |

#### `elwark.folio.admin.v1.Product`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L103). Получатели по RPC: `BA`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.Product.product_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L104) | `string` | `S` | `BA` | G-FOLIO |
| `elwark.folio.admin.v1.Product.current_major` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L105) | `int32` | `S` | `BA` | G-FOLIO |
| `elwark.folio.admin.v1.Product.default_currency` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L106) | `string` | `S` | `BL` · целевой wire открыт | Валюта относится к Billing; поле удаляется из Folio на K1.1. G-BILL. |
| `elwark.folio.admin.v1.Product.default_seats` | [4](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L107) | `int32` | `S` | `BA` | G-FOLIO |
| `elwark.folio.admin.v1.Product.revision` | [5](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L108) | `int64` | `S` | `BA` | G-FOLIO |

#### `elwark.folio.admin.v1.ProductPatch`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L110). Получатели по RPC: `FO`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.ProductPatch.default_currency` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L111) | `string` | `S` | `BL` · целевой wire открыт | Валюта относится к Billing; поле удаляется из Folio на K1.1. G-BILL. |
| `elwark.folio.admin.v1.ProductPatch.default_seats` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L112) | `int32` | `S` | `FO` | G-FOLIO |

#### `elwark.folio.admin.v1.ProviderPriceMapping`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L114). Получатели по RPC: `BA`, `BL`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.ProviderPriceMapping.provider_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L115) | `string` | `S` | `BA`, `BL` | G-FOLIO |
| `elwark.folio.admin.v1.ProviderPriceMapping.item_id` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L116) | `string` | `S` | `BA`, `BL` | G-FOLIO |

#### `elwark.folio.admin.v1.Price`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L118). Получатели по RPC: `BA`, `BL`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.Price.price_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L119) | `elwark.common.v1.ResourceId` | `M` | `BA`, `BL` | G-FOLIO · правило вложенного типа |
| `elwark.folio.admin.v1.Price.product_id` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L120) | `string` | `S` | `BA`, `BL` | G-FOLIO |
| `elwark.folio.admin.v1.Price.currency` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L121) | `string` | `S` | `BA`, `BL` | G-FOLIO |
| `elwark.folio.admin.v1.Price.amount_minor` | [4](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L122) | `int64` | `S` | `BA`, `BL` | G-FOLIO |
| `elwark.folio.admin.v1.Price.seats` | [5](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L123) | `int32` | `S` | `BA`, `BL` | G-FOLIO |
| `elwark.folio.admin.v1.Price.active` | [6](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L124) | `bool` | `S` | `BA`, `BL` | G-FOLIO |
| `elwark.folio.admin.v1.Price.provider_mappings` | [7](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L125) | `repeated elwark.folio.admin.v1.ProviderPriceMapping` | `R` | `BA`, `BL` | G-FOLIO · правило вложенного типа |
| `elwark.folio.admin.v1.Price.revision` | [8](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L126) | `int64` | `S` | `BA`, `BL` | G-FOLIO |

#### `elwark.folio.admin.v1.ProductDetails`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L128). Получатели по RPC: `BA`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.ProductDetails.product` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L129) | `elwark.folio.admin.v1.Product` | `M` | `BA` | G-FOLIO · правило вложенного типа |
| `elwark.folio.admin.v1.ProductDetails.recent_prices` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L130) | `repeated elwark.folio.admin.v1.Price` | `R` | `BL` · целевой wire открыт | Цены принадлежат Billing. В целевом Folio-получателе поля нет. G-BILL. |

#### `elwark.folio.admin.v1.FeatureFlag`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L132). Получатели по RPC: `BA`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.FeatureFlag.flag_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L133) | `string` | `S` | `BA` | G-FOLIO |
| `elwark.folio.admin.v1.FeatureFlag.product_id` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L134) | `string` | `S` | `BA` | G-FOLIO |
| `elwark.folio.admin.v1.FeatureFlag.name` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L135) | `string` | `S` | `BA` | G-FOLIO |
| `elwark.folio.admin.v1.FeatureFlag.paused` | [4](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L136) | `bool` | `S` | `BA` | G-FOLIO |
| `elwark.folio.admin.v1.FeatureFlag.minimum_version` | [5](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L137) | `optional string` | `O` | `BA` | G-FOLIO |
| `elwark.folio.admin.v1.FeatureFlag.maximum_version` | [6](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L138) | `optional string` | `O` | `BA` | G-FOLIO |
| `elwark.folio.admin.v1.FeatureFlag.revision` | [7](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L139) | `int64` | `S` | `BA` | G-FOLIO |

#### `elwark.folio.admin.v1.FeatureFlagPatch`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L141). Получатели по RPC: `FO`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.FeatureFlagPatch.name` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L142) | `string` | `S` | `FO` | G-FOLIO |
| `elwark.folio.admin.v1.FeatureFlagPatch.paused` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L143) | `bool` | `S` | `FO` | G-FOLIO |
| `elwark.folio.admin.v1.FeatureFlagPatch.minimum_version` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L144) | `optional string` | `O` | `FO` | G-FOLIO |
| `elwark.folio.admin.v1.FeatureFlagPatch.maximum_version` | [4](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L145) | `optional string` | `O` | `FO` | G-FOLIO |

#### `elwark.folio.admin.v1.ReleaseSummary`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L147). Получатели по RPC: `BA`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.ReleaseSummary.release_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L148) | `elwark.common.v1.ResourceId` | `M` | `BA` | G-FOLIO · правило вложенного типа |
| `elwark.folio.admin.v1.ReleaseSummary.product_id` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L149) | `string` | `S` | `BA` | G-FOLIO |
| `elwark.folio.admin.v1.ReleaseSummary.major_version` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L150) | `int32` | `S` | `BA` | G-FOLIO |
| `elwark.folio.admin.v1.ReleaseSummary.version` | [4](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L151) | `string` | `S` | `BA` | G-FOLIO |
| `elwark.folio.admin.v1.ReleaseSummary.channel` | [5](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L152) | `string` | `S` | `BA` | G-FOLIO |
| `elwark.folio.admin.v1.ReleaseSummary.minimum_os` | [6](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L153) | `string` | `S` | `BA` | G-FOLIO |
| `elwark.folio.admin.v1.ReleaseSummary.architecture` | [7](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L154) | `string` | `S` | `BA` | G-FOLIO |
| `elwark.folio.admin.v1.ReleaseSummary.status` | [8](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L155) | `string` | `S` | `BA` | G-FOLIO |
| `elwark.folio.admin.v1.ReleaseSummary.published_at` | [9](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L156) | `google.protobuf.Timestamp` | `M` | `BA` | G-FOLIO |

#### `elwark.folio.admin.v1.ArtifactSummary`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L158). Получатели по RPC: `BA`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.ArtifactSummary.release_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L159) | `elwark.common.v1.ResourceId` | `M` | `BA` | G-FOLIO · правило вложенного типа |
| `elwark.folio.admin.v1.ArtifactSummary.object_key` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L160) | `string` | `S` | `BA` | Внутренний идентификатор объекта. Решение о raw object key в BFF и ограничения — G-FOLIO. Credentials и signed URLs сюда не входят. |
| `elwark.folio.admin.v1.ArtifactSummary.size_bytes` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L161) | `int64` | `S` | `BA` | G-FOLIO |
| `elwark.folio.admin.v1.ArtifactSummary.sha256` | [4](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L162) | `string` | `S` | `BA` | Дайджест SHA-256. Wire-формат/регистр и проверка размера — G-FOLIO. |

#### `elwark.folio.admin.v1.CleanupSummary`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L164). Получатели по RPC: `BA`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.CleanupSummary.object_key` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L165) | `string` | `S` | `BA` | Внутренний идентификатор cleanup. Допустимость этого поля в BFF — G-FOLIO. |
| `elwark.folio.admin.v1.CleanupSummary.status` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L166) | `string` | `S` | `BA` | G-FOLIO |
| `elwark.folio.admin.v1.CleanupSummary.delete_after` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L167) | `google.protobuf.Timestamp` | `M` | `BA` | G-FOLIO |
| `elwark.folio.admin.v1.CleanupSummary.deleted_at` | [4](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L168) | `google.protobuf.Timestamp` | `M` | `BA` | G-FOLIO |

#### `elwark.folio.admin.v1.RegistrationSummary`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L170). Получатели по RPC: `BA`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.RegistrationSummary.product_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L171) | `string` | `S` | `BA` | Черновая регистрация ключей версий OHTTP. Исключить из целевой схемы на K1.1/G-FOLIO. |
| `elwark.folio.admin.v1.RegistrationSummary.version` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L172) | `string` | `S` | `BA` | Черновая регистрация ключей версий OHTTP. Исключить из целевой схемы на K1.1/G-FOLIO. |
| `elwark.folio.admin.v1.RegistrationSummary.release_id` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L173) | `elwark.common.v1.ResourceId` | `M` | `BA` | Черновая регистрация ключей версий OHTTP. Исключить из целевой схемы на K1.1/G-FOLIO. |
| `elwark.folio.admin.v1.RegistrationSummary.status` | [4](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L174) | `string` | `S` | `BA` | Черновая регистрация ключей версий OHTTP. Исключить из целевой схемы на K1.1/G-FOLIO. |
| `elwark.folio.admin.v1.RegistrationSummary.revoked_at` | [5](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L175) | `google.protobuf.Timestamp` | `M` | `BA` | Черновая регистрация ключей версий OHTTP. Исключить из целевой схемы на K1.1/G-FOLIO. |

#### `elwark.folio.admin.v1.ReleaseDetails`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L177). Получатели по RPC: `BA`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.ReleaseDetails.release` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L178) | `elwark.folio.admin.v1.ReleaseSummary` | `M` | `BA` | G-FOLIO · правило вложенного типа |
| `elwark.folio.admin.v1.ReleaseDetails.artifacts` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L179) | `repeated elwark.folio.admin.v1.ArtifactSummary` | `R` | `BA` | G-FOLIO · правило вложенного типа |
| `elwark.folio.admin.v1.ReleaseDetails.registrations` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L180) | `repeated elwark.folio.admin.v1.RegistrationSummary` | `R` | `BA` | Черновая регистрация ключей версий OHTTP. Исключить из целевой схемы на K1.1/G-FOLIO. |

#### `elwark.folio.admin.v1.ProductAccountSummary`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L182). Получатели по RPC: `PA`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.ProductAccountSummary.account_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L183) | `elwark.common.v1.AccountId` | `M` | `PA` | G-FOLIO · правило вложенного типа |
| `elwark.folio.admin.v1.ProductAccountSummary.display_name` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L184) | `optional string` | `O` | `PA` | G-FOLIO |
| `elwark.folio.admin.v1.ProductAccountSummary.product_access` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L185) | `bool` | `S` | `PA` | G-FOLIO |
| `elwark.folio.admin.v1.ProductAccountSummary.license_count` | [4](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L186) | `int64` | `S` | `PA` | G-FOLIO |
| `elwark.folio.admin.v1.ProductAccountSummary.revision` | [5](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L187) | `int64` | `S` | `PA` | G-FOLIO |

#### `elwark.folio.admin.v1.ProductAuditEvent`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L189). Получатели по RPC: `X`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.ProductAuditEvent.event_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L190) | `elwark.common.v1.ResourceId` | `M` | `X` | G-DROP · правило вложенного типа |
| `elwark.folio.admin.v1.ProductAuditEvent.actor_account_id` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L191) | `elwark.common.v1.AccountId` | `M` | `X` | G-DROP · правило вложенного типа |
| `elwark.folio.admin.v1.ProductAuditEvent.action` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L192) | `string` | `S` | `X` | G-DROP |
| `elwark.folio.admin.v1.ProductAuditEvent.resource_id` | [4](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L193) | `string` | `S` | `X` | G-DROP |
| `elwark.folio.admin.v1.ProductAuditEvent.occurred_at` | [5](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L194) | `google.protobuf.Timestamp` | `M` | `X` | G-DROP |
| `elwark.folio.admin.v1.ProductAuditEvent.trace_id` | [6](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/models.proto#L195) | `string` | `S` | `X` | G-DROP |
### `elwark/folio/admin/v1/overview_service.proto`

[Исходник](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/overview_service.proto).

#### `elwark.folio.admin.v1.GetOverviewRequest`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/overview_service.proto#L11). Получатели по RPC: `FO`. Ограничения отдельных полей указаны ниже.
Полей нет.

#### `elwark.folio.admin.v1.GetOverviewResponse`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/overview_service.proto#L13). Получатели по RPC: `BA`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.GetOverviewResponse.active_licenses` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/overview_service.proto#L14) | `int64` | `S` | `BA` | G-FOLIO |
| `elwark.folio.admin.v1.GetOverviewResponse.pending_orders` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/overview_service.proto#L15) | `int64` | `S` | `BA` | Счётчик черновой сводки Folio. Убрать из целевой схемы Folio. Соответствующие операции чтения принадлежат Billing. K1.1/G-FOLIO и K1.4. |
| `elwark.folio.admin.v1.GetOverviewResponse.failed_payment_events` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/overview_service.proto#L16) | `int64` | `S` | `BA` | Счётчик черновой сводки Folio. Убрать из целевой схемы Folio. Соответствующие операции чтения принадлежат Billing. K1.1/G-FOLIO и K1.4. |
| `elwark.folio.admin.v1.GetOverviewResponse.service_state` | [4](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/overview_service.proto#L17) | `string` | `S` | `BA` | G-FOLIO |
### `elwark/folio/admin/v1/product_account_service.proto`

[Исходник](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/product_account_service.proto).

#### `elwark.folio.admin.v1.ListAccountsRequest`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/product_account_service.proto#L17). Получатели по RPC: `PA`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.ListAccountsRequest.page` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/product_account_service.proto#L18) | `elwark.common.v1.PageRequest` | `M` | `PA` | G-FOLIO · правило вложенного типа |
| `elwark.folio.admin.v1.ListAccountsRequest.product_access` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/product_account_service.proto#L19) | `optional bool` | `O` | `PA` | G-FOLIO |

#### `elwark.folio.admin.v1.ListAccountsResponse`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/product_account_service.proto#L22). Получатели по RPC: `PA`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.ListAccountsResponse.items` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/product_account_service.proto#L23) | `repeated elwark.folio.admin.v1.ProductAccountSummary` | `R` | `PA` | G-FOLIO · правило вложенного типа |
| `elwark.folio.admin.v1.ListAccountsResponse.total` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/product_account_service.proto#L24) | `int64` | `S` | `PA` | G-FOLIO · метаданные выборки, общая пагинация выше |
| `elwark.folio.admin.v1.ListAccountsResponse.page` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/product_account_service.proto#L25) | `int32` | `S` | `PA` | G-FOLIO · метаданные выборки, общая пагинация выше |
| `elwark.folio.admin.v1.ListAccountsResponse.page_size` | [4](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/product_account_service.proto#L26) | `int32` | `S` | `PA` | G-FOLIO · метаданные выборки, общая пагинация выше |

#### `elwark.folio.admin.v1.GetAccountRequest`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/product_account_service.proto#L29). Получатели по RPC: `PA`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.GetAccountRequest.account_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/product_account_service.proto#L30) | `elwark.common.v1.AccountId` | `M` | `PA` | G-FOLIO · правило вложенного типа |

#### `elwark.folio.admin.v1.GetAccountResponse`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/product_account_service.proto#L33). Получатели по RPC: `PA`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.GetAccountResponse.account` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/product_account_service.proto#L34) | `elwark.folio.admin.v1.ProductAccountSummary` | `M` | `PA` | G-FOLIO · правило вложенного типа |

#### `elwark.folio.admin.v1.ListAccountLicensesRequest`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/product_account_service.proto#L37). Получатели по RPC: `PA`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.ListAccountLicensesRequest.account_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/product_account_service.proto#L38) | `elwark.common.v1.AccountId` | `M` | `PA` | G-FOLIO · правило вложенного типа |
| `elwark.folio.admin.v1.ListAccountLicensesRequest.page` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/product_account_service.proto#L39) | `elwark.common.v1.PageRequest` | `M` | `PA` | G-FOLIO · правило вложенного типа |

#### `elwark.folio.admin.v1.ListAccountLicensesResponse`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/product_account_service.proto#L42). Получатели по RPC: `PA`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.ListAccountLicensesResponse.items` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/product_account_service.proto#L43) | `repeated elwark.folio.admin.v1.LicenseSummary` | `R` | `PA` | G-FOLIO · правило вложенного типа |
| `elwark.folio.admin.v1.ListAccountLicensesResponse.total` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/product_account_service.proto#L44) | `int64` | `S` | `PA` | G-FOLIO · метаданные выборки, общая пагинация выше |
| `elwark.folio.admin.v1.ListAccountLicensesResponse.page` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/product_account_service.proto#L45) | `int32` | `S` | `PA` | G-FOLIO · метаданные выборки, общая пагинация выше |
| `elwark.folio.admin.v1.ListAccountLicensesResponse.page_size` | [4](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/product_account_service.proto#L46) | `int32` | `S` | `PA` | G-FOLIO · метаданные выборки, общая пагинация выше |

#### `elwark.folio.admin.v1.SetProductAccessRequest`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/product_account_service.proto#L49). Получатели по RPC: `PA`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.SetProductAccessRequest.account_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/product_account_service.proto#L50) | `elwark.common.v1.AccountId` | `M` | `PA` | G-FOLIO · правило вложенного типа |
| `elwark.folio.admin.v1.SetProductAccessRequest.enabled` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/product_account_service.proto#L51) | `bool` | `S` | `PA` | G-FOLIO |
| `elwark.folio.admin.v1.SetProductAccessRequest.mutation` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/product_account_service.proto#L52) | `elwark.common.v1.MutationContext` | `M` | `PA` | G-FOLIO · правило вложенного типа |

#### `elwark.folio.admin.v1.SetProductAccessResponse`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/product_account_service.proto#L55). Получатели по RPC: `PA`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.SetProductAccessResponse.account` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/product_account_service.proto#L56) | `elwark.folio.admin.v1.ProductAccountSummary` | `M` | `PA` | G-FOLIO · правило вложенного типа |
### `elwark/folio/admin/v1/release_service.proto`

[Исходник](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/release_service.proto).

#### `elwark.folio.admin.v1.ListReleasesRequest`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/release_service.proto#L18). Получатели по RPC: `FO`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.ListReleasesRequest.page` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/release_service.proto#L19) | `elwark.common.v1.PageRequest` | `M` | `FO` | G-FOLIO · правило вложенного типа |
| `elwark.folio.admin.v1.ListReleasesRequest.product_id` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/release_service.proto#L20) | `optional string` | `O` | `FO` | G-FOLIO |
| `elwark.folio.admin.v1.ListReleasesRequest.channel` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/release_service.proto#L21) | `optional string` | `O` | `FO` | G-FOLIO |
| `elwark.folio.admin.v1.ListReleasesRequest.status` | [4](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/release_service.proto#L22) | `optional string` | `O` | `FO` | G-FOLIO |

#### `elwark.folio.admin.v1.ListReleasesResponse`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/release_service.proto#L25). Получатели по RPC: `BA`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.ListReleasesResponse.items` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/release_service.proto#L26) | `repeated elwark.folio.admin.v1.ReleaseSummary` | `R` | `BA` | G-FOLIO · правило вложенного типа |
| `elwark.folio.admin.v1.ListReleasesResponse.total` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/release_service.proto#L27) | `int64` | `S` | `BA` | G-FOLIO · метаданные выборки, общая пагинация выше |
| `elwark.folio.admin.v1.ListReleasesResponse.page` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/release_service.proto#L28) | `int32` | `S` | `BA` | G-FOLIO · метаданные выборки, общая пагинация выше |
| `elwark.folio.admin.v1.ListReleasesResponse.page_size` | [4](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/release_service.proto#L29) | `int32` | `S` | `BA` | G-FOLIO · метаданные выборки, общая пагинация выше |

#### `elwark.folio.admin.v1.GetReleaseRequest`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/release_service.proto#L32). Получатели по RPC: `FO`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.GetReleaseRequest.release_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/release_service.proto#L33) | `elwark.common.v1.ResourceId` | `M` | `FO` | G-FOLIO · правило вложенного типа |

#### `elwark.folio.admin.v1.GetReleaseResponse`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/release_service.proto#L36). Получатели по RPC: `BA`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.GetReleaseResponse.release` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/release_service.proto#L37) | `elwark.folio.admin.v1.ReleaseDetails` | `M` | `BA` | G-FOLIO · правило вложенного типа |

#### `elwark.folio.admin.v1.ListArtifactsRequest`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/release_service.proto#L40). Получатели по RPC: `FO`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.ListArtifactsRequest.page` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/release_service.proto#L41) | `elwark.common.v1.PageRequest` | `M` | `FO` | G-FOLIO · правило вложенного типа |
| `elwark.folio.admin.v1.ListArtifactsRequest.release_id` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/release_service.proto#L42) | `optional elwark.common.v1.ResourceId` | `M` | `FO` | G-FOLIO · правило вложенного типа |

#### `elwark.folio.admin.v1.ListArtifactsResponse`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/release_service.proto#L45). Получатели по RPC: `BA`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.ListArtifactsResponse.items` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/release_service.proto#L46) | `repeated elwark.folio.admin.v1.ArtifactSummary` | `R` | `BA` | G-FOLIO · правило вложенного типа |
| `elwark.folio.admin.v1.ListArtifactsResponse.total` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/release_service.proto#L47) | `int64` | `S` | `BA` | G-FOLIO · метаданные выборки, общая пагинация выше |
| `elwark.folio.admin.v1.ListArtifactsResponse.page` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/release_service.proto#L48) | `int32` | `S` | `BA` | G-FOLIO · метаданные выборки, общая пагинация выше |
| `elwark.folio.admin.v1.ListArtifactsResponse.page_size` | [4](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/release_service.proto#L49) | `int32` | `S` | `BA` | G-FOLIO · метаданные выборки, общая пагинация выше |

#### `elwark.folio.admin.v1.ListStorageCleanupRequest`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/release_service.proto#L52). Получатели по RPC: `FO`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.ListStorageCleanupRequest.page` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/release_service.proto#L53) | `elwark.common.v1.PageRequest` | `M` | `FO` | G-FOLIO · правило вложенного типа |
| `elwark.folio.admin.v1.ListStorageCleanupRequest.status` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/release_service.proto#L54) | `optional string` | `O` | `FO` | G-FOLIO |

#### `elwark.folio.admin.v1.ListStorageCleanupResponse`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/release_service.proto#L57). Получатели по RPC: `BA`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.ListStorageCleanupResponse.items` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/release_service.proto#L58) | `repeated elwark.folio.admin.v1.CleanupSummary` | `R` | `BA` | G-FOLIO · правило вложенного типа |
| `elwark.folio.admin.v1.ListStorageCleanupResponse.total` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/release_service.proto#L59) | `int64` | `S` | `BA` | G-FOLIO · метаданные выборки, общая пагинация выше |
| `elwark.folio.admin.v1.ListStorageCleanupResponse.page` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/release_service.proto#L60) | `int32` | `S` | `BA` | G-FOLIO · метаданные выборки, общая пагинация выше |
| `elwark.folio.admin.v1.ListStorageCleanupResponse.page_size` | [4](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/release_service.proto#L61) | `int32` | `S` | `BA` | G-FOLIO · метаданные выборки, общая пагинация выше |

#### `elwark.folio.admin.v1.ListDesktopRegistrationsRequest`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/release_service.proto#L64). Получатели по RPC: `FO`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.ListDesktopRegistrationsRequest.page` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/release_service.proto#L65) | `elwark.common.v1.PageRequest` | `M` | `FO` | Черновая регистрация ключей версий OHTTP. Исключить из целевой схемы на K1.1/G-FOLIO. |
| `elwark.folio.admin.v1.ListDesktopRegistrationsRequest.product_id` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/release_service.proto#L66) | `optional string` | `O` | `FO` | Черновая регистрация ключей версий OHTTP. Исключить из целевой схемы на K1.1/G-FOLIO. |
| `elwark.folio.admin.v1.ListDesktopRegistrationsRequest.version` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/release_service.proto#L67) | `optional string` | `O` | `FO` | Черновая регистрация ключей версий OHTTP. Исключить из целевой схемы на K1.1/G-FOLIO. |
| `elwark.folio.admin.v1.ListDesktopRegistrationsRequest.status` | [4](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/release_service.proto#L68) | `optional string` | `O` | `FO` | Черновая регистрация ключей версий OHTTP. Исключить из целевой схемы на K1.1/G-FOLIO. |

#### `elwark.folio.admin.v1.ListDesktopRegistrationsResponse`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/release_service.proto#L71). Получатели по RPC: `BA`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.folio.admin.v1.ListDesktopRegistrationsResponse.items` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/release_service.proto#L72) | `repeated elwark.folio.admin.v1.RegistrationSummary` | `R` | `BA` | Черновая регистрация ключей версий OHTTP. Исключить из целевой схемы на K1.1/G-FOLIO. |
| `elwark.folio.admin.v1.ListDesktopRegistrationsResponse.total` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/release_service.proto#L73) | `int64` | `S` | `BA` | Черновая регистрация ключей версий OHTTP. Исключить из целевой схемы на K1.1/G-FOLIO. |
| `elwark.folio.admin.v1.ListDesktopRegistrationsResponse.page` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/release_service.proto#L74) | `int32` | `S` | `BA` | Черновая регистрация ключей версий OHTTP. Исключить из целевой схемы на K1.1/G-FOLIO. |
| `elwark.folio.admin.v1.ListDesktopRegistrationsResponse.page_size` | [4](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/release_service.proto#L75) | `int32` | `S` | `BA` | Черновая регистрация ключей версий OHTTP. Исключить из целевой схемы на K1.1/G-FOLIO. |
### `elwark/identity/accounts/v1/account_read_service.proto`

[Исходник](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/accounts/v1/account_read_service.proto).

#### `elwark.identity.accounts.v1.GetAccountRequest`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/accounts/v1/account_read_service.proto#L17). Получатели по RPC: `IR`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.identity.accounts.v1.GetAccountRequest.account_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/accounts/v1/account_read_service.proto#L18) | `elwark.common.v1.AccountId` | `M` | `IR` | G-READ · правило вложенного типа |

#### `elwark.identity.accounts.v1.GetAccountResponse`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/accounts/v1/account_read_service.proto#L21). Получатели по RPC: `PR`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.identity.accounts.v1.GetAccountResponse.account` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/accounts/v1/account_read_service.proto#L22) | `elwark.identity.accounts.v1.AccountSummary` | `M` | `PR` | G-READ · правило вложенного типа |

#### `elwark.identity.accounts.v1.BatchGetAccountsRequest`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/accounts/v1/account_read_service.proto#L25). Получатели по RPC: `IR`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.identity.accounts.v1.BatchGetAccountsRequest.account_ids` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/accounts/v1/account_read_service.proto#L26) | `repeated elwark.common.v1.AccountId` | `R` | `IR` | До 100 элементов; допустимость каждого ID проверяет вызывающий продукт. |

#### `elwark.identity.accounts.v1.BatchGetAccountsResponse`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/accounts/v1/account_read_service.proto#L29). Получатели по RPC: `PR`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.identity.accounts.v1.BatchGetAccountsResponse.results` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/accounts/v1/account_read_service.proto#L30) | `repeated elwark.identity.accounts.v1.AccountLookupResult` | `R` | `PR` | В порядке входа; недоступному ID соответствует unavailable. Кодирование unavailable и повторяющиеся ID — G-READ. |

#### `elwark.identity.accounts.v1.GetAccountStateRequest`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/accounts/v1/account_read_service.proto#L33). Получатели по RPC: `IR`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.identity.accounts.v1.GetAccountStateRequest.account_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/accounts/v1/account_read_service.proto#L34) | `elwark.common.v1.AccountId` | `M` | `IR` | G-READ · правило вложенного типа |

#### `elwark.identity.accounts.v1.GetAccountStateResponse`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/accounts/v1/account_read_service.proto#L37). Получатели по RPC: `PR`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.identity.accounts.v1.GetAccountStateResponse.state` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/accounts/v1/account_read_service.proto#L38) | `elwark.identity.accounts.v1.AccountDeliveryState` | `M` | `PR` | G-READ · правило вложенного типа |

#### `elwark.identity.accounts.v1.GetApplicationMembershipRequest`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/accounts/v1/account_read_service.proto#L41). Получатели по RPC: `X`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.identity.accounts.v1.GetApplicationMembershipRequest.account_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/accounts/v1/account_read_service.proto#L42) | `elwark.common.v1.AccountId` | `M` | `X` | G-DROP · правило вложенного типа |

#### `elwark.identity.accounts.v1.GetApplicationMembershipResponse`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/accounts/v1/account_read_service.proto#L45). Получатели по RPC: `X`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.identity.accounts.v1.GetApplicationMembershipResponse.membership` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/accounts/v1/account_read_service.proto#L46) | `elwark.identity.accounts.v1.MembershipSummary` | `M` | `X` | G-DROP · правило вложенного типа |
### `elwark/identity/accounts/v1/models.proto`

[Исходник](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/accounts/v1/models.proto).

#### `elwark.identity.accounts.v1.AccountSummary`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/accounts/v1/models.proto#L15). Получатели по RPC: `PR`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.identity.accounts.v1.AccountSummary.account_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/accounts/v1/models.proto#L16) | `elwark.common.v1.AccountId` | `M` | `PR` | G-READ · правило вложенного типа |
| `elwark.identity.accounts.v1.AccountSummary.display_name` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/accounts/v1/models.proto#L17) | `string` | `S` | `PR` | G-READ |
| `elwark.identity.accounts.v1.AccountSummary.avatar_uri` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/accounts/v1/models.proto#L18) | `optional string` | `O` | `PR` | G-READ |
| `elwark.identity.accounts.v1.AccountSummary.locale` | [4](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/accounts/v1/models.proto#L19) | `string` | `S` | `PR` | G-READ |
| `elwark.identity.accounts.v1.AccountSummary.time_zone` | [5](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/accounts/v1/models.proto#L20) | `string` | `S` | `PR` | G-READ |
| `elwark.identity.accounts.v1.AccountSummary.state` | [6](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/accounts/v1/models.proto#L21) | `elwark.identity.accounts.v1.AccountState` | `S` | `PR` | G-READ · enum выше |
| `elwark.identity.accounts.v1.AccountSummary.revision` (срез M00; решено удалить, зарезервировать имя и номер 7 до выпуска) | [7](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/accounts/v1/models.proto#L22) | `int64` | `S` | `PR` | G-READ |

#### `elwark.identity.accounts.v1.AccountLookupResult`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/accounts/v1/models.proto#L24). Получатели по RPC: `PR`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.identity.accounts.v1.AccountLookupResult.account_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/accounts/v1/models.proto#L25) | `elwark.common.v1.AccountId` | `M` | `PR` | G-READ · правило вложенного типа |
| `elwark.identity.accounts.v1.AccountLookupResult.account` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/accounts/v1/models.proto#L26) | `optional elwark.identity.accounts.v1.AccountSummary` | `M` | `PR` | Наличие отделяет успешную выдачу от недоступного результата; wire-детали unavailable — G-READ. |

#### `elwark.identity.accounts.v1.AccountDeliveryState`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/accounts/v1/models.proto#L28). Получатели по RPC: `PR`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.identity.accounts.v1.AccountDeliveryState.account_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/accounts/v1/models.proto#L29) | `elwark.common.v1.AccountId` | `M` | `PR` | G-READ · правило вложенного типа |
| `elwark.identity.accounts.v1.AccountDeliveryState.state` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/accounts/v1/models.proto#L30) | `elwark.identity.accounts.v1.AccountState` | `S` | `PR` | G-READ · enum выше |
| `elwark.identity.accounts.v1.AccountDeliveryState.revision` (срез M00; решено удалить, зарезервировать имя и номер 3 до выпуска) | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/accounts/v1/models.proto#L31) | `int64` | `S` | `PR` | G-READ |
| `elwark.identity.accounts.v1.AccountDeliveryState.available_channels` | [4](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/accounts/v1/models.proto#L32) | `repeated string` | `R` | `PR` | Коды доступных каналов; список без адресов и контактов. Закрытый словарь и правила выдачи — G-READ. |

#### `elwark.identity.accounts.v1.MembershipSummary`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/accounts/v1/models.proto#L34). Получатели по RPC: `X`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.identity.accounts.v1.MembershipSummary.account_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/accounts/v1/models.proto#L35) | `elwark.common.v1.AccountId` | `M` | `X` | G-DROP · правило вложенного типа |
| `elwark.identity.accounts.v1.MembershipSummary.application_id` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/accounts/v1/models.proto#L36) | `string` | `S` | `X` | G-DROP |
| `elwark.identity.accounts.v1.MembershipSummary.active` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/accounts/v1/models.proto#L37) | `bool` | `S` | `X` | G-DROP |
| `elwark.identity.accounts.v1.MembershipSummary.revision` | [4](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/accounts/v1/models.proto#L38) | `int64` | `S` | `X` | G-DROP |
### `elwark/identity/admin/v1/account_admin_service.proto`

[Исходник](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/account_admin_service.proto).

#### `elwark.identity.admin.v1.ListAccountsRequest`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/account_admin_service.proto#L23). Получатели по RPC: `IA`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.identity.admin.v1.ListAccountsRequest.page` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/account_admin_service.proto#L24) | `elwark.common.v1.PageRequest` | `M` | `IA` | G-ADMIN · правило вложенного типа |
| `elwark.identity.admin.v1.ListAccountsRequest.application_id` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/account_admin_service.proto#L25) | `optional string` | `O` | `IA` | Для Identity draft связан с общей фильтрацией приложений; membership удаляется, судьба фильтра — G-ADMIN. |
| `elwark.identity.admin.v1.ListAccountsRequest.state` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/account_admin_service.proto#L26) | `optional string` | `O` | `IA` | G-ADMIN |

#### `elwark.identity.admin.v1.ListAccountsResponse`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/account_admin_service.proto#L29). Получатели по RPC: `BI`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.identity.admin.v1.ListAccountsResponse.items` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/account_admin_service.proto#L30) | `repeated elwark.identity.admin.v1.AdminAccount` | `R` | `BI` | G-ADMIN · правило вложенного типа |
| `elwark.identity.admin.v1.ListAccountsResponse.total` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/account_admin_service.proto#L31) | `int64` | `S` | `BI` | G-ADMIN · метаданные выборки, общая пагинация выше |
| `elwark.identity.admin.v1.ListAccountsResponse.page` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/account_admin_service.proto#L32) | `int32` | `S` | `BI` | G-ADMIN · метаданные выборки, общая пагинация выше |
| `elwark.identity.admin.v1.ListAccountsResponse.page_size` | [4](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/account_admin_service.proto#L33) | `int32` | `S` | `BI` | G-ADMIN · метаданные выборки, общая пагинация выше |

#### `elwark.identity.admin.v1.GetAccountRequest`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/account_admin_service.proto#L36). Получатели по RPC: `IA`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.identity.admin.v1.GetAccountRequest.account_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/account_admin_service.proto#L37) | `elwark.common.v1.AccountId` | `M` | `IA` | G-ADMIN · правило вложенного типа |

#### `elwark.identity.admin.v1.GetAccountResponse`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/account_admin_service.proto#L40). Получатели по RPC: `BI`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.identity.admin.v1.GetAccountResponse.account` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/account_admin_service.proto#L41) | `elwark.identity.admin.v1.AdminAccount` | `M` | `BI` | G-ADMIN · правило вложенного типа |

#### `elwark.identity.admin.v1.UpdateAccountRequest`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/account_admin_service.proto#L44). Получатели по RPC: `IA`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.identity.admin.v1.UpdateAccountRequest.account_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/account_admin_service.proto#L45) | `elwark.common.v1.AccountId` | `M` | `IA` | G-ADMIN · правило вложенного типа |
| `elwark.identity.admin.v1.UpdateAccountRequest.patch` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/account_admin_service.proto#L46) | `elwark.identity.admin.v1.AccountProfilePatch` | `M` | `IA` | Черновой staff profile patch. Целевой staff-интерфейс управляет только ролями. K1.1/G-ADMIN. |
| `elwark.identity.admin.v1.UpdateAccountRequest.fields` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/account_admin_service.proto#L47) | `google.protobuf.FieldMask` | `M` | `IA` | Черновой staff profile patch. Целевой staff-интерфейс управляет только ролями. K1.1/G-ADMIN. |
| `elwark.identity.admin.v1.UpdateAccountRequest.mutation` | [4](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/account_admin_service.proto#L48) | `elwark.common.v1.MutationContext` | `M` | `IA` | G-ADMIN · правило вложенного типа |

#### `elwark.identity.admin.v1.UpdateAccountResponse`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/account_admin_service.proto#L51). Получатели по RPC: `BI`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.identity.admin.v1.UpdateAccountResponse.account` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/account_admin_service.proto#L52) | `elwark.identity.admin.v1.AdminAccount` | `M` | `BI` | G-ADMIN · правило вложенного типа |

#### `elwark.identity.admin.v1.BlockAccountRequest`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/account_admin_service.proto#L55). Получатели по RPC: `IA`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.identity.admin.v1.BlockAccountRequest.account_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/account_admin_service.proto#L56) | `elwark.common.v1.AccountId` | `M` | `IA` | G-ADMIN · правило вложенного типа |
| `elwark.identity.admin.v1.BlockAccountRequest.blocked_until` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/account_admin_service.proto#L57) | `google.protobuf.Timestamp` | `M` | `IA` | Текущее message поле срока. Незаполненное поле отсутствует на wire; это свойство черновика. На K1.1 убрать по принятой политике ручной разблокировки. [Решения владельца][decisions]. |
| `elwark.identity.admin.v1.BlockAccountRequest.mutation` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/account_admin_service.proto#L58) | `elwark.common.v1.MutationContext` | `M` | `IA` | G-ADMIN · правило вложенного типа |

#### `elwark.identity.admin.v1.BlockAccountResponse`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/account_admin_service.proto#L61). Получатели по RPC: `BI`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.identity.admin.v1.BlockAccountResponse.account` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/account_admin_service.proto#L62) | `elwark.identity.admin.v1.AdminAccount` | `M` | `BI` | G-ADMIN · правило вложенного типа |

#### `elwark.identity.admin.v1.UnblockAccountRequest`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/account_admin_service.proto#L65). Получатели по RPC: `IA`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.identity.admin.v1.UnblockAccountRequest.account_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/account_admin_service.proto#L66) | `elwark.common.v1.AccountId` | `M` | `IA` | G-ADMIN · правило вложенного типа |
| `elwark.identity.admin.v1.UnblockAccountRequest.mutation` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/account_admin_service.proto#L67) | `elwark.common.v1.MutationContext` | `M` | `IA` | G-ADMIN · правило вложенного типа |

#### `elwark.identity.admin.v1.UnblockAccountResponse`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/account_admin_service.proto#L70). Получатели по RPC: `BI`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.identity.admin.v1.UnblockAccountResponse.account` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/account_admin_service.proto#L71) | `elwark.identity.admin.v1.AdminAccount` | `M` | `BI` | G-ADMIN · правило вложенного типа |

#### `elwark.identity.admin.v1.DeleteAccountRequest`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/account_admin_service.proto#L74). Получатели по RPC: `IA`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.identity.admin.v1.DeleteAccountRequest.account_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/account_admin_service.proto#L75) | `elwark.common.v1.AccountId` | `M` | `IA` | G-ADMIN · правило вложенного типа |
| `elwark.identity.admin.v1.DeleteAccountRequest.mutation` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/account_admin_service.proto#L76) | `elwark.common.v1.MutationContext` | `M` | `IA` | G-ADMIN · правило вложенного типа |

#### `elwark.identity.admin.v1.DeleteAccountResponse`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/account_admin_service.proto#L79). Получатели по RPC: `BI`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.identity.admin.v1.DeleteAccountResponse.receipt` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/account_admin_service.proto#L80) | `elwark.common.v1.MutationReceipt` | `M` | `BI` | G-ADMIN · правило вложенного типа |

#### `elwark.identity.admin.v1.ListExternalIdentitiesRequest`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/account_admin_service.proto#L83). Получатели по RPC: `IA`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.identity.admin.v1.ListExternalIdentitiesRequest.account_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/account_admin_service.proto#L84) | `elwark.common.v1.AccountId` | `M` | `IA` | G-ADMIN · правило вложенного типа |
| `elwark.identity.admin.v1.ListExternalIdentitiesRequest.page` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/account_admin_service.proto#L85) | `elwark.common.v1.PageRequest` | `M` | `IA` | G-ADMIN · правило вложенного типа |

#### `elwark.identity.admin.v1.ListExternalIdentitiesResponse`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/account_admin_service.proto#L88). Получатели по RPC: `BI`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.identity.admin.v1.ListExternalIdentitiesResponse.items` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/account_admin_service.proto#L89) | `repeated elwark.identity.admin.v1.ExternalIdentitySummary` | `R` | `BI` | G-ADMIN · правило вложенного типа |
| `elwark.identity.admin.v1.ListExternalIdentitiesResponse.total` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/account_admin_service.proto#L90) | `int64` | `S` | `BI` | G-ADMIN · метаданные выборки, общая пагинация выше |
| `elwark.identity.admin.v1.ListExternalIdentitiesResponse.page` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/account_admin_service.proto#L91) | `int32` | `S` | `BI` | G-ADMIN · метаданные выборки, общая пагинация выше |
| `elwark.identity.admin.v1.ListExternalIdentitiesResponse.page_size` | [4](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/account_admin_service.proto#L92) | `int32` | `S` | `BI` | G-ADMIN · метаданные выборки, общая пагинация выше |

#### `elwark.identity.admin.v1.UnlinkExternalIdentityRequest`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/account_admin_service.proto#L95). Получатели по RPC: `IA`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.identity.admin.v1.UnlinkExternalIdentityRequest.account_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/account_admin_service.proto#L96) | `elwark.common.v1.AccountId` | `M` | `IA` | G-ADMIN · правило вложенного типа |
| `elwark.identity.admin.v1.UnlinkExternalIdentityRequest.identity_id` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/account_admin_service.proto#L97) | `elwark.common.v1.ResourceId` | `M` | `IA` | G-ADMIN · правило вложенного типа |
| `elwark.identity.admin.v1.UnlinkExternalIdentityRequest.mutation` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/account_admin_service.proto#L98) | `elwark.common.v1.MutationContext` | `M` | `IA` | G-ADMIN · правило вложенного типа |

#### `elwark.identity.admin.v1.UnlinkExternalIdentityResponse`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/account_admin_service.proto#L101). Получатели по RPC: `BI`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.identity.admin.v1.UnlinkExternalIdentityResponse.receipt` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/account_admin_service.proto#L102) | `elwark.common.v1.MutationReceipt` | `M` | `BI` | G-ADMIN · правило вложенного типа |
### `elwark/identity/admin/v1/contact_admin_service.proto`

[Исходник](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/contact_admin_service.proto).

#### `elwark.identity.admin.v1.ListContactPointsRequest`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/contact_admin_service.proto#L14). Получатели по RPC: `IA`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.identity.admin.v1.ListContactPointsRequest.account_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/contact_admin_service.proto#L15) | `elwark.common.v1.AccountId` | `M` | `IA` | G-ADMIN · правило вложенного типа |
| `elwark.identity.admin.v1.ListContactPointsRequest.page` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/contact_admin_service.proto#L16) | `elwark.common.v1.PageRequest` | `M` | `IA` | G-ADMIN · правило вложенного типа |

#### `elwark.identity.admin.v1.ListContactPointsResponse`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/contact_admin_service.proto#L19). Получатели по RPC: `BI`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.identity.admin.v1.ListContactPointsResponse.items` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/contact_admin_service.proto#L20) | `repeated elwark.identity.admin.v1.ContactPoint` | `R` | `BI` | G-ADMIN · правило вложенного типа |
| `elwark.identity.admin.v1.ListContactPointsResponse.total` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/contact_admin_service.proto#L21) | `int64` | `S` | `BI` | G-ADMIN · метаданные выборки, общая пагинация выше |
| `elwark.identity.admin.v1.ListContactPointsResponse.page` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/contact_admin_service.proto#L22) | `int32` | `S` | `BI` | G-ADMIN · метаданные выборки, общая пагинация выше |
| `elwark.identity.admin.v1.ListContactPointsResponse.page_size` | [4](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/contact_admin_service.proto#L23) | `int32` | `S` | `BI` | G-ADMIN · метаданные выборки, общая пагинация выше |
### `elwark/identity/admin/v1/membership_admin_service.proto`

[Исходник](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/membership_admin_service.proto).

#### `elwark.identity.admin.v1.ListMembershipsRequest`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/membership_admin_service.proto#L16). Получатели по RPC: `X`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.identity.admin.v1.ListMembershipsRequest.application_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/membership_admin_service.proto#L17) | `string` | `S` | `X` | G-DROP |
| `elwark.identity.admin.v1.ListMembershipsRequest.account_id` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/membership_admin_service.proto#L18) | `optional elwark.common.v1.AccountId` | `M` | `X` | G-DROP · правило вложенного типа |
| `elwark.identity.admin.v1.ListMembershipsRequest.page` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/membership_admin_service.proto#L19) | `elwark.common.v1.PageRequest` | `M` | `X` | G-DROP · правило вложенного типа |

#### `elwark.identity.admin.v1.ListMembershipsResponse`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/membership_admin_service.proto#L22). Получатели по RPC: `X`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.identity.admin.v1.ListMembershipsResponse.items` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/membership_admin_service.proto#L23) | `repeated elwark.identity.admin.v1.Membership` | `R` | `X` | G-DROP · правило вложенного типа |
| `elwark.identity.admin.v1.ListMembershipsResponse.total` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/membership_admin_service.proto#L24) | `int64` | `S` | `X` | G-DROP · метаданные выборки, общая пагинация выше |
| `elwark.identity.admin.v1.ListMembershipsResponse.page` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/membership_admin_service.proto#L25) | `int32` | `S` | `X` | G-DROP · метаданные выборки, общая пагинация выше |
| `elwark.identity.admin.v1.ListMembershipsResponse.page_size` | [4](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/membership_admin_service.proto#L26) | `int32` | `S` | `X` | G-DROP · метаданные выборки, общая пагинация выше |

#### `elwark.identity.admin.v1.EnsureMembershipRequest`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/membership_admin_service.proto#L29). Получатели по RPC: `X`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.identity.admin.v1.EnsureMembershipRequest.account_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/membership_admin_service.proto#L30) | `elwark.common.v1.AccountId` | `M` | `X` | G-DROP · правило вложенного типа |
| `elwark.identity.admin.v1.EnsureMembershipRequest.application_id` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/membership_admin_service.proto#L31) | `string` | `S` | `X` | G-DROP |
| `elwark.identity.admin.v1.EnsureMembershipRequest.mutation` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/membership_admin_service.proto#L32) | `elwark.common.v1.MutationContext` | `M` | `X` | G-DROP · правило вложенного типа |

#### `elwark.identity.admin.v1.EnsureMembershipResponse`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/membership_admin_service.proto#L35). Получатели по RPC: `X`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.identity.admin.v1.EnsureMembershipResponse.membership` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/membership_admin_service.proto#L36) | `elwark.identity.admin.v1.Membership` | `M` | `X` | G-DROP · правило вложенного типа |

#### `elwark.identity.admin.v1.DisableMembershipRequest`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/membership_admin_service.proto#L39). Получатели по RPC: `X`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.identity.admin.v1.DisableMembershipRequest.account_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/membership_admin_service.proto#L40) | `elwark.common.v1.AccountId` | `M` | `X` | G-DROP · правило вложенного типа |
| `elwark.identity.admin.v1.DisableMembershipRequest.application_id` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/membership_admin_service.proto#L41) | `string` | `S` | `X` | G-DROP |
| `elwark.identity.admin.v1.DisableMembershipRequest.mutation` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/membership_admin_service.proto#L42) | `elwark.common.v1.MutationContext` | `M` | `X` | G-DROP · правило вложенного типа |

#### `elwark.identity.admin.v1.DisableMembershipResponse`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/membership_admin_service.proto#L45). Получатели по RPC: `X`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.identity.admin.v1.DisableMembershipResponse.membership` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/membership_admin_service.proto#L46) | `elwark.identity.admin.v1.Membership` | `M` | `X` | G-DROP · правило вложенного типа |
### `elwark/identity/admin/v1/message_admin_service.proto`

[Исходник](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/message_admin_service.proto).

#### `elwark.identity.admin.v1.ListMessageRequestsRequest`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/message_admin_service.proto#L18). Получатели по RPC: `IA`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.identity.admin.v1.ListMessageRequestsRequest.page` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/message_admin_service.proto#L19) | `elwark.common.v1.PageRequest` | `M` | `IA` | G-ADMIN · правило вложенного типа |
| `elwark.identity.admin.v1.ListMessageRequestsRequest.application_id` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/message_admin_service.proto#L20) | `optional string` | `O` | `IA` | G-ADMIN |
| `elwark.identity.admin.v1.ListMessageRequestsRequest.account_id` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/message_admin_service.proto#L21) | `optional elwark.common.v1.AccountId` | `M` | `IA` | G-ADMIN · правило вложенного типа |
| `elwark.identity.admin.v1.ListMessageRequestsRequest.status` | [4](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/message_admin_service.proto#L22) | `optional string` | `O` | `IA` | G-ADMIN |

#### `elwark.identity.admin.v1.ListMessageRequestsResponse`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/message_admin_service.proto#L25). Получатели по RPC: `BI`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.identity.admin.v1.ListMessageRequestsResponse.items` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/message_admin_service.proto#L26) | `repeated elwark.identity.admin.v1.MessageRequestSummary` | `R` | `BI` | G-ADMIN · правило вложенного типа |
| `elwark.identity.admin.v1.ListMessageRequestsResponse.total` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/message_admin_service.proto#L27) | `int64` | `S` | `BI` | G-ADMIN · метаданные выборки, общая пагинация выше |
| `elwark.identity.admin.v1.ListMessageRequestsResponse.page` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/message_admin_service.proto#L28) | `int32` | `S` | `BI` | G-ADMIN · метаданные выборки, общая пагинация выше |
| `elwark.identity.admin.v1.ListMessageRequestsResponse.page_size` | [4](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/message_admin_service.proto#L29) | `int32` | `S` | `BI` | G-ADMIN · метаданные выборки, общая пагинация выше |

#### `elwark.identity.admin.v1.GetMessageRequestRequest`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/message_admin_service.proto#L32). Получатели по RPC: `IA`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.identity.admin.v1.GetMessageRequestRequest.message_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/message_admin_service.proto#L33) | `elwark.common.v1.ResourceId` | `M` | `IA` | G-ADMIN · правило вложенного типа |

#### `elwark.identity.admin.v1.GetMessageRequestResponse`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/message_admin_service.proto#L36). Получатели по RPC: `BI`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.identity.admin.v1.GetMessageRequestResponse.message` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/message_admin_service.proto#L37) | `elwark.identity.admin.v1.MessageRequestSummary` | `M` | `BI` | G-ADMIN · правило вложенного типа |

#### `elwark.identity.admin.v1.RetryMessageRequestRequest`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/message_admin_service.proto#L40). Получатели по RPC: `X`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.identity.admin.v1.RetryMessageRequestRequest.message_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/message_admin_service.proto#L41) | `elwark.common.v1.ResourceId` | `M` | `X` | G-DROP · правило вложенного типа |
| `elwark.identity.admin.v1.RetryMessageRequestRequest.mutation` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/message_admin_service.proto#L42) | `elwark.common.v1.MutationContext` | `M` | `X` | G-DROP · правило вложенного типа |

#### `elwark.identity.admin.v1.RetryMessageRequestResponse`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/message_admin_service.proto#L45). Получатели по RPC: `X`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.identity.admin.v1.RetryMessageRequestResponse.message` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/message_admin_service.proto#L46) | `elwark.identity.admin.v1.MessageRequestSummary` | `M` | `X` | G-DROP · правило вложенного типа |

#### `elwark.identity.admin.v1.CancelMessageRequestRequest`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/message_admin_service.proto#L49). Получатели по RPC: `X`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.identity.admin.v1.CancelMessageRequestRequest.message_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/message_admin_service.proto#L50) | `elwark.common.v1.ResourceId` | `M` | `X` | G-DROP · правило вложенного типа |
| `elwark.identity.admin.v1.CancelMessageRequestRequest.mutation` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/message_admin_service.proto#L51) | `elwark.common.v1.MutationContext` | `M` | `X` | G-DROP · правило вложенного типа |

#### `elwark.identity.admin.v1.CancelMessageRequestResponse`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/message_admin_service.proto#L54). Получатели по RPC: `X`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.identity.admin.v1.CancelMessageRequestResponse.message` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/message_admin_service.proto#L55) | `elwark.identity.admin.v1.MessageRequestSummary` | `M` | `X` | G-DROP · правило вложенного типа |

#### `elwark.identity.admin.v1.RequestMessageReconciliationRequest`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/message_admin_service.proto#L58). Получатели по RPC: `X`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.identity.admin.v1.RequestMessageReconciliationRequest.message_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/message_admin_service.proto#L59) | `elwark.common.v1.ResourceId` | `M` | `X` | G-DROP · правило вложенного типа |
| `elwark.identity.admin.v1.RequestMessageReconciliationRequest.mutation` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/message_admin_service.proto#L60) | `elwark.common.v1.MutationContext` | `M` | `X` | G-DROP · правило вложенного типа |

#### `elwark.identity.admin.v1.RequestMessageReconciliationResponse`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/message_admin_service.proto#L63). Получатели по RPC: `X`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.identity.admin.v1.RequestMessageReconciliationResponse.receipt` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/message_admin_service.proto#L64) | `elwark.common.v1.MutationReceipt` | `M` | `X` | G-DROP · правило вложенного типа |
### `elwark/identity/admin/v1/models.proto`

[Исходник](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/models.proto).

#### `elwark.identity.admin.v1.AdminAccount`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/models.proto#L10). Получатели по RPC: `BI`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.identity.admin.v1.AdminAccount.account_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/models.proto#L11) | `elwark.common.v1.AccountId` | `M` | `BI` | G-ADMIN · правило вложенного типа |
| `elwark.identity.admin.v1.AdminAccount.display_name` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/models.proto#L12) | `string` | `S` | `BI` | G-ADMIN |
| `elwark.identity.admin.v1.AdminAccount.first_name` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/models.proto#L13) | `optional string` | `O` | `BI` | G-ADMIN |
| `elwark.identity.admin.v1.AdminAccount.last_name` | [4](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/models.proto#L14) | `optional string` | `O` | `BI` | G-ADMIN |
| `elwark.identity.admin.v1.AdminAccount.locale` | [5](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/models.proto#L15) | `string` | `S` | `BI` | G-ADMIN |
| `elwark.identity.admin.v1.AdminAccount.time_zone` | [6](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/models.proto#L16) | `string` | `S` | `BI` | G-ADMIN |
| `elwark.identity.admin.v1.AdminAccount.avatar_uri` | [7](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/models.proto#L17) | `optional string` | `O` | `BI` | G-ADMIN |
| `elwark.identity.admin.v1.AdminAccount.active` | [8](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/models.proto#L18) | `bool` | `S` | `BI` | G-ADMIN |
| `elwark.identity.admin.v1.AdminAccount.created_at` | [9](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/models.proto#L19) | `google.protobuf.Timestamp` | `M` | `BI` | G-ADMIN |
| `elwark.identity.admin.v1.AdminAccount.last_sign_in_at` | [10](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/models.proto#L20) | `google.protobuf.Timestamp` | `M` | `BI` | G-ADMIN |
| `elwark.identity.admin.v1.AdminAccount.block_reason` | [11](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/models.proto#L21) | `optional string` | `O` | `BI` | Только безопасные административные метаданные Identity. Состав выдачи и нормализация текста — G-ADMIN. |
| `elwark.identity.admin.v1.AdminAccount.blocked_until` | [12](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/models.proto#L22) | `google.protobuf.Timestamp` | `M` | `BI` | Текущее message поле срока. Незаполненное поле отсутствует на wire; это свойство черновика. На K1.1 убрать по принятой политике ручной разблокировки. [Решения владельца][decisions]. |
| `elwark.identity.admin.v1.AdminAccount.revision` | [13](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/models.proto#L23) | `int64` | `S` | `BI` | G-ADMIN |

#### `elwark.identity.admin.v1.AccountProfilePatch`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/models.proto#L25). Получатели по RPC: `IA`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.identity.admin.v1.AccountProfilePatch.display_name` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/models.proto#L26) | `string` | `S` | `IA` | Черновой staff profile patch. Целевой staff-интерфейс управляет только ролями. K1.1/G-ADMIN. |
| `elwark.identity.admin.v1.AccountProfilePatch.first_name` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/models.proto#L27) | `optional string` | `O` | `IA` | Черновой staff profile patch. Целевой staff-интерфейс управляет только ролями. K1.1/G-ADMIN. |
| `elwark.identity.admin.v1.AccountProfilePatch.last_name` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/models.proto#L28) | `optional string` | `O` | `IA` | Черновой staff profile patch. Целевой staff-интерфейс управляет только ролями. K1.1/G-ADMIN. |
| `elwark.identity.admin.v1.AccountProfilePatch.locale` | [4](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/models.proto#L29) | `string` | `S` | `IA` | Черновой staff profile patch. Целевой staff-интерфейс управляет только ролями. K1.1/G-ADMIN. |
| `elwark.identity.admin.v1.AccountProfilePatch.time_zone` | [5](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/models.proto#L30) | `string` | `S` | `IA` | Черновой staff profile patch. Целевой staff-интерфейс управляет только ролями. K1.1/G-ADMIN. |
| `elwark.identity.admin.v1.AccountProfilePatch.avatar_uri` | [6](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/models.proto#L31) | `optional string` | `O` | `IA` | Черновой staff profile patch. Целевой staff-интерфейс управляет только ролями. K1.1/G-ADMIN. |

#### `elwark.identity.admin.v1.ContactPoint`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/models.proto#L33). Получатели по RPC: `BI`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.identity.admin.v1.ContactPoint.contact_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/models.proto#L34) | `elwark.common.v1.ResourceId` | `M` | `BI` | G-ADMIN · правило вложенного типа |
| `elwark.identity.admin.v1.ContactPoint.channel_code` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/models.proto#L35) | `string` | `S` | `BI` | G-ADMIN |
| `elwark.identity.admin.v1.ContactPoint.address` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/models.proto#L36) | `string` | `S` | `BI` · только ContactAdmin | Контактный адрес. Допуск только Identity ContactAdmin и авторизованное Identity-представление Backoffice. Маскирование и лимит — G-ADMIN. |
| `elwark.identity.admin.v1.ContactPoint.verified` | [4](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/models.proto#L37) | `bool` | `S` | `BI` | G-ADMIN |
| `elwark.identity.admin.v1.ContactPoint.primary` | [5](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/models.proto#L38) | `bool` | `S` | `BI` | G-ADMIN |
| `elwark.identity.admin.v1.ContactPoint.verified_at` | [6](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/models.proto#L39) | `google.protobuf.Timestamp` | `M` | `BI` | G-ADMIN |
| `elwark.identity.admin.v1.ContactPoint.delivery_state` | [7](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/models.proto#L40) | `string` | `S` | `BI` | Контактный статус черновика. Словарь и связь с упрощённой очередью — G-ADMIN/G-MSG. |
| `elwark.identity.admin.v1.ContactPoint.revision` | [8](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/models.proto#L41) | `int64` | `S` | `BI` | G-ADMIN |

#### `elwark.identity.admin.v1.ExternalIdentitySummary`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/models.proto#L43). Получатели по RPC: `BI`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.identity.admin.v1.ExternalIdentitySummary.identity_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/models.proto#L44) | `elwark.common.v1.ResourceId` | `M` | `BI` | G-ADMIN · правило вложенного типа |
| `elwark.identity.admin.v1.ExternalIdentitySummary.provider_code` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/models.proto#L45) | `string` | `S` | `BI` | В целевом входе Google/Microsoft. Ни внешний `ProviderKey`, ни OAuth токен не выдаются. |
| `elwark.identity.admin.v1.ExternalIdentitySummary.linked_at` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/models.proto#L46) | `google.protobuf.Timestamp` | `M` | `BI` | G-ADMIN |

#### `elwark.identity.admin.v1.Membership`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/models.proto#L48). Получатели по RPC: `X`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.identity.admin.v1.Membership.membership_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/models.proto#L49) | `elwark.common.v1.ResourceId` | `M` | `X` | G-DROP · правило вложенного типа |
| `elwark.identity.admin.v1.Membership.account_id` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/models.proto#L50) | `elwark.common.v1.AccountId` | `M` | `X` | G-DROP · правило вложенного типа |
| `elwark.identity.admin.v1.Membership.application_id` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/models.proto#L51) | `string` | `S` | `X` | G-DROP |
| `elwark.identity.admin.v1.Membership.active` | [4](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/models.proto#L52) | `bool` | `S` | `X` | G-DROP |
| `elwark.identity.admin.v1.Membership.revision` | [5](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/models.proto#L53) | `int64` | `S` | `X` | G-DROP |

#### `elwark.identity.admin.v1.StaffGrant`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/models.proto#L55). Получатели по RPC: `X`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.identity.admin.v1.StaffGrant.grant_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/models.proto#L56) | `elwark.common.v1.ResourceId` | `M` | `X` | G-DROP · правило вложенного типа |
| `elwark.identity.admin.v1.StaffGrant.account_id` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/models.proto#L57) | `elwark.common.v1.AccountId` | `M` | `X` | G-DROP · правило вложенного типа |
| `elwark.identity.admin.v1.StaffGrant.application_id` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/models.proto#L58) | `string` | `S` | `X` | G-DROP |
| `elwark.identity.admin.v1.StaffGrant.role` | [4](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/models.proto#L59) | `string` | `S` | `X` | G-DROP |
| `elwark.identity.admin.v1.StaffGrant.revision` | [5](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/models.proto#L60) | `int64` | `S` | `X` | G-DROP |
| `elwark.identity.admin.v1.StaffGrant.created_at` | [6](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/models.proto#L61) | `google.protobuf.Timestamp` | `M` | `X` | G-DROP |

#### `elwark.identity.admin.v1.SessionSummary`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/models.proto#L63). Получатели по RPC: `X`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.identity.admin.v1.SessionSummary.session_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/models.proto#L64) | `elwark.common.v1.ResourceId` | `M` | `X` | G-DROP · правило вложенного типа |
| `elwark.identity.admin.v1.SessionSummary.account_id` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/models.proto#L65) | `elwark.common.v1.AccountId` | `M` | `X` | G-DROP · правило вложенного типа |
| `elwark.identity.admin.v1.SessionSummary.staff` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/models.proto#L66) | `bool` | `S` | `X` | G-DROP |
| `elwark.identity.admin.v1.SessionSummary.created_at` | [4](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/models.proto#L67) | `google.protobuf.Timestamp` | `M` | `X` | G-DROP |
| `elwark.identity.admin.v1.SessionSummary.expires_at` | [5](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/models.proto#L68) | `google.protobuf.Timestamp` | `M` | `X` | G-DROP |
| `elwark.identity.admin.v1.SessionSummary.confirmed_at` | [6](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/models.proto#L69) | `google.protobuf.Timestamp` | `M` | `X` | G-DROP |
| `elwark.identity.admin.v1.SessionSummary.active` | [7](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/models.proto#L70) | `bool` | `S` | `X` | G-DROP |

#### `elwark.identity.admin.v1.PasskeySummary`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/models.proto#L72). Получатели по RPC: `BI`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.identity.admin.v1.PasskeySummary.credential_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/models.proto#L73) | `elwark.common.v1.ResourceId` | `M` | `BI` | Идентификатор для отзыва. В safe view нет credential proof, private key или challenge. |
| `elwark.identity.admin.v1.PasskeySummary.name` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/models.proto#L74) | `string` | `S` | `BI` | G-ADMIN |
| `elwark.identity.admin.v1.PasskeySummary.created_at` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/models.proto#L75) | `google.protobuf.Timestamp` | `M` | `BI` | G-ADMIN |
| `elwark.identity.admin.v1.PasskeySummary.last_used_at` | [4](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/models.proto#L76) | `google.protobuf.Timestamp` | `M` | `BI` | G-ADMIN |

#### `elwark.identity.admin.v1.MessageRequestSummary`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/models.proto#L78). Получатели по RPC: `BI`, `X`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.identity.admin.v1.MessageRequestSummary.message_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/models.proto#L79) | `elwark.common.v1.ResourceId` | `M` | `BI`, `X` | G-ADMIN · правило вложенного типа |
| `elwark.identity.admin.v1.MessageRequestSummary.account_id` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/models.proto#L80) | `elwark.common.v1.AccountId` | `M` | `BI`, `X` | G-ADMIN · правило вложенного типа |
| `elwark.identity.admin.v1.MessageRequestSummary.application_id` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/models.proto#L81) | `string` | `S` | `BI`, `X` | G-ADMIN |
| `elwark.identity.admin.v1.MessageRequestSummary.message_type` | [4](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/models.proto#L82) | `string` | `S` | `BI`, `X` | G-ADMIN |
| `elwark.identity.admin.v1.MessageRequestSummary.channel_code` | [5](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/models.proto#L83) | `string` | `S` | `BI`, `X` | G-ADMIN |
| `elwark.identity.admin.v1.MessageRequestSummary.status` | [6](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/models.proto#L84) | `string` | `S` | `BI`, `X` | G-ADMIN |
| `elwark.identity.admin.v1.MessageRequestSummary.attempts` | [7](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/models.proto#L85) | `int32` | `S` | `BI`, `X` | G-ADMIN |
| `elwark.identity.admin.v1.MessageRequestSummary.created_at` | [8](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/models.proto#L86) | `google.protobuf.Timestamp` | `M` | `BI`, `X` | G-ADMIN |
| `elwark.identity.admin.v1.MessageRequestSummary.updated_at` | [9](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/models.proto#L87) | `google.protobuf.Timestamp` | `M` | `BI`, `X` | G-ADMIN |
| `elwark.identity.admin.v1.MessageRequestSummary.error_code` | [10](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/models.proto#L88) | `optional string` | `O` | `BI`, `X` | G-ADMIN |
| `elwark.identity.admin.v1.MessageRequestSummary.revision` | [11](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/models.proto#L89) | `int64` | `S` | `BI`, `X` | G-ADMIN |

#### `elwark.identity.admin.v1.AuditEventSummary`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/models.proto#L91). Получатели по RPC: `X`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.identity.admin.v1.AuditEventSummary.event_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/models.proto#L92) | `elwark.common.v1.ResourceId` | `M` | `X` | G-DROP · правило вложенного типа |
| `elwark.identity.admin.v1.AuditEventSummary.actor_account_id` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/models.proto#L93) | `elwark.common.v1.AccountId` | `M` | `X` | G-DROP · правило вложенного типа |
| `elwark.identity.admin.v1.AuditEventSummary.action` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/models.proto#L94) | `string` | `S` | `X` | G-DROP |
| `elwark.identity.admin.v1.AuditEventSummary.resource_id` | [4](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/models.proto#L95) | `string` | `S` | `X` | G-DROP |
| `elwark.identity.admin.v1.AuditEventSummary.occurred_at` | [5](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/models.proto#L96) | `google.protobuf.Timestamp` | `M` | `X` | G-DROP |
| `elwark.identity.admin.v1.AuditEventSummary.trace_id` | [6](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/models.proto#L97) | `string` | `S` | `X` | G-DROP |

#### `elwark.identity.admin.v1.WorkerSummary`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/models.proto#L99). Получатели по RPC: `BI`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.identity.admin.v1.WorkerSummary.instance_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/models.proto#L100) | `string` | `S` | `BI` | G-ADMIN |
| `elwark.identity.admin.v1.WorkerSummary.leader` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/models.proto#L101) | `bool` | `S` | `BI` | G-ADMIN |
| `elwark.identity.admin.v1.WorkerSummary.heartbeat_at` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/models.proto#L102) | `google.protobuf.Timestamp` | `M` | `BI` | G-ADMIN |
| `elwark.identity.admin.v1.WorkerSummary.state` | [4](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/models.proto#L103) | `string` | `S` | `BI` | G-ADMIN |

#### `elwark.identity.admin.v1.ClientSummary`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/models.proto#L105). Получатели по RPC: `BI`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.identity.admin.v1.ClientSummary.client_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/models.proto#L106) | `string` | `S` | `BI` | G-ADMIN |
| `elwark.identity.admin.v1.ClientSummary.display_name` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/models.proto#L107) | `string` | `S` | `BI` | G-ADMIN |
| `elwark.identity.admin.v1.ClientSummary.permissions` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/models.proto#L108) | `repeated string` | `R` | `BI` | Метаданные зарегистрированного клиента. Не определяют фактический доступ сами по себе. Без ключей. |
| `elwark.identity.admin.v1.ClientSummary.redirect_uris` | [4](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/models.proto#L109) | `repeated string` | `R` | `BI` | Только зарегистрированные redirect URI из safe view, без credential и пользовательских данных. Состав/видимость — G-ADMIN. |
| `elwark.identity.admin.v1.ClientSummary.enabled` | [5](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/models.proto#L110) | `bool` | `S` | `BI` | G-ADMIN |
### `elwark/identity/admin/v1/operations_service.proto`

[Исходник](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/operations_service.proto).

#### `elwark.identity.admin.v1.ListAuditEventsRequest`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/operations_service.proto#L19). Получатели по RPC: `X`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.identity.admin.v1.ListAuditEventsRequest.page` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/operations_service.proto#L20) | `elwark.common.v1.PageRequest` | `M` | `X` | G-DROP · правило вложенного типа |
| `elwark.identity.admin.v1.ListAuditEventsRequest.actor_account_id` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/operations_service.proto#L21) | `optional elwark.common.v1.AccountId` | `M` | `X` | G-DROP · правило вложенного типа |
| `elwark.identity.admin.v1.ListAuditEventsRequest.from` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/operations_service.proto#L22) | `google.protobuf.Timestamp` | `M` | `X` | G-DROP |
| `elwark.identity.admin.v1.ListAuditEventsRequest.to` | [4](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/operations_service.proto#L23) | `google.protobuf.Timestamp` | `M` | `X` | G-DROP |
| `elwark.identity.admin.v1.ListAuditEventsRequest.action` | [5](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/operations_service.proto#L24) | `optional string` | `O` | `X` | G-DROP |

#### `elwark.identity.admin.v1.ListAuditEventsResponse`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/operations_service.proto#L27). Получатели по RPC: `X`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.identity.admin.v1.ListAuditEventsResponse.items` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/operations_service.proto#L28) | `repeated elwark.identity.admin.v1.AuditEventSummary` | `R` | `X` | G-DROP · правило вложенного типа |
| `elwark.identity.admin.v1.ListAuditEventsResponse.total` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/operations_service.proto#L29) | `int64` | `S` | `X` | G-DROP · метаданные выборки, общая пагинация выше |
| `elwark.identity.admin.v1.ListAuditEventsResponse.page` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/operations_service.proto#L30) | `int32` | `S` | `X` | G-DROP · метаданные выборки, общая пагинация выше |
| `elwark.identity.admin.v1.ListAuditEventsResponse.page_size` | [4](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/operations_service.proto#L31) | `int32` | `S` | `X` | G-DROP · метаданные выборки, общая пагинация выше |

#### `elwark.identity.admin.v1.ListWorkersRequest`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/operations_service.proto#L34). Получатели по RPC: `IA`. Ограничения отдельных полей указаны ниже.
Полей нет.

#### `elwark.identity.admin.v1.ListWorkersResponse`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/operations_service.proto#L36). Получатели по RPC: `BI`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.identity.admin.v1.ListWorkersResponse.workers` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/operations_service.proto#L37) | `repeated elwark.identity.admin.v1.WorkerSummary` | `R` | `BI` | G-ADMIN · правило вложенного типа |

#### `elwark.identity.admin.v1.GetMessageQueueOverviewRequest`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/operations_service.proto#L40). Получатели по RPC: `IA`. Ограничения отдельных полей указаны ниже.
Полей нет.

#### `elwark.identity.admin.v1.GetMessageQueueOverviewResponse`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/operations_service.proto#L42). Получатели по RPC: `BI`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.identity.admin.v1.GetMessageQueueOverviewResponse.queued` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/operations_service.proto#L43) | `int64` | `S` | `BI` | G-ADMIN |
| `elwark.identity.admin.v1.GetMessageQueueOverviewResponse.retrying` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/operations_service.proto#L44) | `int64` | `S` | `BI` | G-ADMIN |
| `elwark.identity.admin.v1.GetMessageQueueOverviewResponse.unknown` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/operations_service.proto#L45) | `int64` | `S` | `BI` | G-ADMIN |
| `elwark.identity.admin.v1.GetMessageQueueOverviewResponse.oldest_due_age_seconds` | [4](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/operations_service.proto#L46) | `optional int64` | `O` | `BI` | G-ADMIN |

#### `elwark.identity.admin.v1.ListClientsRequest`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/operations_service.proto#L49). Получатели по RPC: `IA`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.identity.admin.v1.ListClientsRequest.page` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/operations_service.proto#L50) | `elwark.common.v1.PageRequest` | `M` | `IA` | G-ADMIN · правило вложенного типа |

#### `elwark.identity.admin.v1.ListClientsResponse`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/operations_service.proto#L53). Получатели по RPC: `BI`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.identity.admin.v1.ListClientsResponse.items` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/operations_service.proto#L54) | `repeated elwark.identity.admin.v1.ClientSummary` | `R` | `BI` | G-ADMIN · правило вложенного типа |
| `elwark.identity.admin.v1.ListClientsResponse.total` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/operations_service.proto#L55) | `int64` | `S` | `BI` | G-ADMIN · метаданные выборки, общая пагинация выше |
| `elwark.identity.admin.v1.ListClientsResponse.page` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/operations_service.proto#L56) | `int32` | `S` | `BI` | G-ADMIN · метаданные выборки, общая пагинация выше |
| `elwark.identity.admin.v1.ListClientsResponse.page_size` | [4](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/operations_service.proto#L57) | `int32` | `S` | `BI` | G-ADMIN · метаданные выборки, общая пагинация выше |

#### `elwark.identity.admin.v1.GetClientRequest`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/operations_service.proto#L60). Получатели по RPC: `IA`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.identity.admin.v1.GetClientRequest.client_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/operations_service.proto#L61) | `string` | `S` | `IA` | G-ADMIN |

#### `elwark.identity.admin.v1.GetClientResponse`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/operations_service.proto#L64). Получатели по RPC: `BI`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.identity.admin.v1.GetClientResponse.client` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/operations_service.proto#L65) | `elwark.identity.admin.v1.ClientSummary` | `M` | `BI` | G-ADMIN · правило вложенного типа |
### `elwark/identity/admin/v1/session_admin_service.proto`

[Исходник](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/session_admin_service.proto).

#### `elwark.identity.admin.v1.ListSessionsRequest`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/session_admin_service.proto#L18). Получатели по RPC: `X`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.identity.admin.v1.ListSessionsRequest.account_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/session_admin_service.proto#L19) | `elwark.common.v1.AccountId` | `M` | `X` | G-DROP · правило вложенного типа |
| `elwark.identity.admin.v1.ListSessionsRequest.page` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/session_admin_service.proto#L20) | `elwark.common.v1.PageRequest` | `M` | `X` | G-DROP · правило вложенного типа |

#### `elwark.identity.admin.v1.ListSessionsResponse`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/session_admin_service.proto#L23). Получатели по RPC: `X`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.identity.admin.v1.ListSessionsResponse.items` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/session_admin_service.proto#L24) | `repeated elwark.identity.admin.v1.SessionSummary` | `R` | `X` | G-DROP · правило вложенного типа |
| `elwark.identity.admin.v1.ListSessionsResponse.total` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/session_admin_service.proto#L25) | `int64` | `S` | `X` | G-DROP · метаданные выборки, общая пагинация выше |
| `elwark.identity.admin.v1.ListSessionsResponse.page` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/session_admin_service.proto#L26) | `int32` | `S` | `X` | G-DROP · метаданные выборки, общая пагинация выше |
| `elwark.identity.admin.v1.ListSessionsResponse.page_size` | [4](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/session_admin_service.proto#L27) | `int32` | `S` | `X` | G-DROP · метаданные выборки, общая пагинация выше |

#### `elwark.identity.admin.v1.RevokeSessionRequest`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/session_admin_service.proto#L30). Получатели по RPC: `X`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.identity.admin.v1.RevokeSessionRequest.session_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/session_admin_service.proto#L31) | `elwark.common.v1.ResourceId` | `M` | `X` | G-DROP · правило вложенного типа |
| `elwark.identity.admin.v1.RevokeSessionRequest.mutation` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/session_admin_service.proto#L32) | `elwark.common.v1.MutationContext` | `M` | `X` | G-DROP · правило вложенного типа |

#### `elwark.identity.admin.v1.RevokeSessionResponse`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/session_admin_service.proto#L35). Получатели по RPC: `X`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.identity.admin.v1.RevokeSessionResponse.receipt` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/session_admin_service.proto#L36) | `elwark.common.v1.MutationReceipt` | `M` | `X` | G-DROP · правило вложенного типа |

#### `elwark.identity.admin.v1.RevokeAccountSessionsRequest`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/session_admin_service.proto#L39). Получатели по RPC: `IA`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.identity.admin.v1.RevokeAccountSessionsRequest.account_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/session_admin_service.proto#L40) | `elwark.common.v1.AccountId` | `M` | `IA` | G-ADMIN · правило вложенного типа |
| `elwark.identity.admin.v1.RevokeAccountSessionsRequest.mutation` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/session_admin_service.proto#L41) | `elwark.common.v1.MutationContext` | `M` | `IA` | G-ADMIN · правило вложенного типа |

#### `elwark.identity.admin.v1.RevokeAccountSessionsResponse`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/session_admin_service.proto#L44). Получатели по RPC: `BI`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.identity.admin.v1.RevokeAccountSessionsResponse.receipt` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/session_admin_service.proto#L45) | `elwark.common.v1.MutationReceipt` | `M` | `BI` | G-ADMIN · правило вложенного типа |

#### `elwark.identity.admin.v1.ListPasskeysRequest`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/session_admin_service.proto#L48). Получатели по RPC: `IA`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.identity.admin.v1.ListPasskeysRequest.account_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/session_admin_service.proto#L49) | `elwark.common.v1.AccountId` | `M` | `IA` | G-ADMIN · правило вложенного типа |
| `elwark.identity.admin.v1.ListPasskeysRequest.page` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/session_admin_service.proto#L50) | `elwark.common.v1.PageRequest` | `M` | `IA` | G-ADMIN · правило вложенного типа |

#### `elwark.identity.admin.v1.ListPasskeysResponse`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/session_admin_service.proto#L53). Получатели по RPC: `BI`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.identity.admin.v1.ListPasskeysResponse.items` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/session_admin_service.proto#L54) | `repeated elwark.identity.admin.v1.PasskeySummary` | `R` | `BI` | G-ADMIN · правило вложенного типа |
| `elwark.identity.admin.v1.ListPasskeysResponse.total` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/session_admin_service.proto#L55) | `int64` | `S` | `BI` | G-ADMIN · метаданные выборки, общая пагинация выше |
| `elwark.identity.admin.v1.ListPasskeysResponse.page` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/session_admin_service.proto#L56) | `int32` | `S` | `BI` | G-ADMIN · метаданные выборки, общая пагинация выше |
| `elwark.identity.admin.v1.ListPasskeysResponse.page_size` | [4](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/session_admin_service.proto#L57) | `int32` | `S` | `BI` | G-ADMIN · метаданные выборки, общая пагинация выше |

#### `elwark.identity.admin.v1.RevokePasskeyRequest`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/session_admin_service.proto#L60). Получатели по RPC: `IA`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.identity.admin.v1.RevokePasskeyRequest.account_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/session_admin_service.proto#L61) | `elwark.common.v1.AccountId` | `M` | `IA` | G-ADMIN · правило вложенного типа |
| `elwark.identity.admin.v1.RevokePasskeyRequest.credential_id` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/session_admin_service.proto#L62) | `elwark.common.v1.ResourceId` | `M` | `IA` | G-ADMIN · правило вложенного типа |
| `elwark.identity.admin.v1.RevokePasskeyRequest.mutation` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/session_admin_service.proto#L63) | `elwark.common.v1.MutationContext` | `M` | `IA` | G-ADMIN · правило вложенного типа |

#### `elwark.identity.admin.v1.RevokePasskeyResponse`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/session_admin_service.proto#L66). Получатели по RPC: `BI`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.identity.admin.v1.RevokePasskeyResponse.receipt` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/session_admin_service.proto#L67) | `elwark.common.v1.MutationReceipt` | `M` | `BI` | G-ADMIN · правило вложенного типа |
### `elwark/identity/admin/v1/staff_admin_service.proto`

[Исходник](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/staff_admin_service.proto).

#### `elwark.identity.admin.v1.ListGrantsRequest`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/staff_admin_service.proto#L17). Получатели по RPC: `X`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.identity.admin.v1.ListGrantsRequest.account_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/staff_admin_service.proto#L18) | `optional elwark.common.v1.AccountId` | `M` | `X` | G-DROP · правило вложенного типа |
| `elwark.identity.admin.v1.ListGrantsRequest.application_id` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/staff_admin_service.proto#L19) | `optional string` | `O` | `X` | G-DROP |
| `elwark.identity.admin.v1.ListGrantsRequest.page` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/staff_admin_service.proto#L20) | `elwark.common.v1.PageRequest` | `M` | `X` | G-DROP · правило вложенного типа |

#### `elwark.identity.admin.v1.ListGrantsResponse`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/staff_admin_service.proto#L23). Получатели по RPC: `X`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.identity.admin.v1.ListGrantsResponse.items` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/staff_admin_service.proto#L24) | `repeated elwark.identity.admin.v1.StaffGrant` | `R` | `X` | G-DROP · правило вложенного типа |
| `elwark.identity.admin.v1.ListGrantsResponse.total` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/staff_admin_service.proto#L25) | `int64` | `S` | `X` | G-DROP · метаданные выборки, общая пагинация выше |
| `elwark.identity.admin.v1.ListGrantsResponse.page` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/staff_admin_service.proto#L26) | `int32` | `S` | `X` | G-DROP · метаданные выборки, общая пагинация выше |
| `elwark.identity.admin.v1.ListGrantsResponse.page_size` | [4](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/staff_admin_service.proto#L27) | `int32` | `S` | `X` | G-DROP · метаданные выборки, общая пагинация выше |

#### `elwark.identity.admin.v1.GrantRoleRequest`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/staff_admin_service.proto#L30). Получатели по RPC: `X`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.identity.admin.v1.GrantRoleRequest.account_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/staff_admin_service.proto#L31) | `elwark.common.v1.AccountId` | `M` | `X` | G-DROP · правило вложенного типа |
| `elwark.identity.admin.v1.GrantRoleRequest.application_id` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/staff_admin_service.proto#L32) | `string` | `S` | `X` | G-DROP |
| `elwark.identity.admin.v1.GrantRoleRequest.role` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/staff_admin_service.proto#L33) | `string` | `S` | `X` | G-DROP |
| `elwark.identity.admin.v1.GrantRoleRequest.mutation` | [4](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/staff_admin_service.proto#L34) | `elwark.common.v1.MutationContext` | `M` | `X` | G-DROP · правило вложенного типа |

#### `elwark.identity.admin.v1.GrantRoleResponse`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/staff_admin_service.proto#L37). Получатели по RPC: `X`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.identity.admin.v1.GrantRoleResponse.grant` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/staff_admin_service.proto#L38) | `elwark.identity.admin.v1.StaffGrant` | `M` | `X` | G-DROP · правило вложенного типа |

#### `elwark.identity.admin.v1.RevokeGrantRequest`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/staff_admin_service.proto#L41). Получатели по RPC: `X`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.identity.admin.v1.RevokeGrantRequest.grant_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/staff_admin_service.proto#L42) | `elwark.common.v1.ResourceId` | `M` | `X` | G-DROP · правило вложенного типа |
| `elwark.identity.admin.v1.RevokeGrantRequest.mutation` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/staff_admin_service.proto#L43) | `elwark.common.v1.MutationContext` | `M` | `X` | G-DROP · правило вложенного типа |

#### `elwark.identity.admin.v1.RevokeGrantResponse`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/staff_admin_service.proto#L46). Получатели по RPC: `X`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.identity.admin.v1.RevokeGrantResponse.receipt` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/staff_admin_service.proto#L47) | `elwark.common.v1.MutationReceipt` | `M` | `X` | G-DROP · правило вложенного типа |

#### `elwark.identity.admin.v1.GetEffectivePermissionsRequest`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/staff_admin_service.proto#L50). Получатели по RPC: `X`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.identity.admin.v1.GetEffectivePermissionsRequest.account_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/staff_admin_service.proto#L51) | `elwark.common.v1.AccountId` | `M` | `X` | G-DROP · правило вложенного типа |
| `elwark.identity.admin.v1.GetEffectivePermissionsRequest.application_id` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/staff_admin_service.proto#L52) | `string` | `S` | `X` | G-DROP |

#### `elwark.identity.admin.v1.GetEffectivePermissionsResponse`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/staff_admin_service.proto#L55). Получатели по RPC: `X`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.identity.admin.v1.GetEffectivePermissionsResponse.permissions` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/staff_admin_service.proto#L56) | `repeated string` | `R` | `X` | G-DROP |
| `elwark.identity.admin.v1.GetEffectivePermissionsResponse.revision` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/staff_admin_service.proto#L57) | `int64` | `S` | `X` | G-DROP |
### `elwark/identity/events/v1/account_events_receiver_service.proto`

[Исходник](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/events/v1/account_events_receiver_service.proto).

#### `elwark.identity.events.v1.AccountCreated`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/events/v1/account_events_receiver_service.proto#L10). Получатели по RPC: `EV`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.identity.events.v1.AccountCreated.display_name` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/events/v1/account_events_receiver_service.proto#L11) | `string` | `S` | `EV` · черновик, обязательный продуктовый подписчик не подтверждён | G-EVENT |
| `elwark.identity.events.v1.AccountCreated.locale` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/events/v1/account_events_receiver_service.proto#L12) | `string` | `S` | `EV` · черновик, обязательный продуктовый подписчик не подтверждён | G-EVENT |
| `elwark.identity.events.v1.AccountCreated.time_zone` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/events/v1/account_events_receiver_service.proto#L13) | `string` | `S` | `EV` · черновик, обязательный продуктовый подписчик не подтверждён | G-EVENT |

#### `elwark.identity.events.v1.ProfileUpdated`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/events/v1/account_events_receiver_service.proto#L15). Получатели по RPC: `EV`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.identity.events.v1.ProfileUpdated.display_name` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/events/v1/account_events_receiver_service.proto#L16) | `string` | `S` | `EV` · черновик, обязательный продуктовый подписчик не подтверждён | G-EVENT |
| `elwark.identity.events.v1.ProfileUpdated.locale` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/events/v1/account_events_receiver_service.proto#L17) | `string` | `S` | `EV` · черновик, обязательный продуктовый подписчик не подтверждён | G-EVENT |
| `elwark.identity.events.v1.ProfileUpdated.time_zone` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/events/v1/account_events_receiver_service.proto#L18) | `string` | `S` | `EV` · черновик, обязательный продуктовый подписчик не подтверждён | G-EVENT |
| `elwark.identity.events.v1.ProfileUpdated.avatar_uri` | [4](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/events/v1/account_events_receiver_service.proto#L19) | `optional string` | `O` | `EV` · черновик, обязательный продуктовый подписчик не подтверждён | G-EVENT |

#### `elwark.identity.events.v1.AccountDisabled`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/events/v1/account_events_receiver_service.proto#L21). Получатели по RPC: `EV`. Ограничения отдельных полей указаны ниже.
Полей нет.

#### `elwark.identity.events.v1.AccountDeleted`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/events/v1/account_events_receiver_service.proto#L22). Получатели по RPC: `EV`. Ограничения отдельных полей указаны ниже.
Полей нет.

#### `elwark.identity.events.v1.AccountEnabled`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/master/proto/elwark/identity/events/v1/account_events_receiver_service.proto). Получатели по RPC: `EV`. Ограничения отдельных полей указаны ниже.
Полей нет. Тип события `elwark.identity.account.enabled.v1`: Identity публикует его атомарно при ручной разблокировке входа сотрудником; подписчик вправе игнорировать.

#### `elwark.identity.events.v1.StaffGrantChanged`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/events/v1/account_events_receiver_service.proto#L23). Получатели по RPC: `EV`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.identity.events.v1.StaffGrantChanged.application_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/events/v1/account_events_receiver_service.proto#L24) | `string` | `S` | `X` | G-DROP |
| `elwark.identity.events.v1.StaffGrantChanged.revision` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/events/v1/account_events_receiver_service.proto#L25) | `int64` | `S` | `X` | G-DROP |

#### `elwark.identity.events.v1.AccountEvent`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/events/v1/account_events_receiver_service.proto#L27). Получатели по RPC: `EV`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.identity.events.v1.AccountEvent.event_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/events/v1/account_events_receiver_service.proto#L28) | `string` | `S` | `EV` | Идентификатор дедупликации у подписчика. Формат, длина и правила совместимости — G-EVENT. |
| `elwark.identity.events.v1.AccountEvent.account_id` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/events/v1/account_events_receiver_service.proto#L29) | `elwark.common.v1.AccountId` | `M` | `EV` | G-EVENT · правило вложенного типа |
| `elwark.identity.events.v1.AccountEvent.account_revision` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/events/v1/account_events_receiver_service.proto#L30) | `int64` | `S` | `EV` | Ревизия для упорядочивания локального применения; старое событие не отменяет tombstone. G-EVENT. |
| `elwark.identity.events.v1.AccountEvent.occurred_at` | [4](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/events/v1/account_events_receiver_service.proto#L31) | `google.protobuf.Timestamp` | `M` | `EV` | G-EVENT |
| `elwark.identity.events.v1.AccountEvent.created` | [10](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/events/v1/account_events_receiver_service.proto#L33) | `elwark.identity.events.v1.AccountCreated` | `U (event)` | `EV` · черновик, обязательный продуктовый подписчик не подтверждён | G-EVENT · правило вложенного типа |
| `elwark.identity.events.v1.AccountEvent.profile_updated` | [11](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/events/v1/account_events_receiver_service.proto#L34) | `elwark.identity.events.v1.ProfileUpdated` | `U (event)` | `EV` · черновик, обязательный продуктовый подписчик не подтверждён | G-EVENT · правило вложенного типа |
| `elwark.identity.events.v1.AccountEvent.disabled` | [12](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/events/v1/account_events_receiver_service.proto#L35) | `elwark.identity.events.v1.AccountDisabled` | `U (event)` | `EV` · черновик, обязательный продуктовый подписчик не подтверждён | G-EVENT · правило вложенного типа |
| `elwark.identity.events.v1.AccountEvent.deleted` | [13](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/events/v1/account_events_receiver_service.proto#L36) | `elwark.identity.events.v1.AccountDeleted` | `U (event)` | `EV` | G-EVENT · правило вложенного типа |
| `elwark.identity.events.v1.AccountEvent.staff_grant_changed` | [14](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/events/v1/account_events_receiver_service.proto#L37) | `elwark.identity.events.v1.StaffGrantChanged` | `U (event)` | `X` | G-DROP · правило вложенного типа |
| `elwark.identity.events.v1.AccountEvent.enabled` | [9](https://github.com/nmakhmutov/Elwark.Contracts/blob/master/proto/elwark/identity/events/v1/account_events_receiver_service.proto) | `elwark.identity.events.v1.AccountEnabled` | `U (event)` | `EV` · черновик, обязательный продуктовый подписчик не подтверждён | G-EVENT · правило вложенного типа |

#### `elwark.identity.events.v1.DeliverAccountEventRequest`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/events/v1/account_events_receiver_service.proto#L46). Получатели по RPC: `EV`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.identity.events.v1.DeliverAccountEventRequest.event` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/events/v1/account_events_receiver_service.proto#L47) | `elwark.identity.events.v1.AccountEvent` | `M` | `EV` | G-EVENT · правило вложенного типа |

#### `elwark.identity.events.v1.DeliverAccountEventResponse`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/events/v1/account_events_receiver_service.proto#L49). Получатели по RPC: `EW`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.identity.events.v1.DeliverAccountEventResponse.event_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/events/v1/account_events_receiver_service.proto#L50) | `string` | `S` | `EW` | Подтверждение относится к тому же event_id. Правило обработки mismatch — G-EVENT. |
| `elwark.identity.events.v1.DeliverAccountEventResponse.outcome` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/events/v1/account_events_receiver_service.proto#L51) | `elwark.identity.events.v1.DeliveryAckOutcome` | `S` | `EW` | Только понятный ACK durable receive/apply у подписчика. Физическая очистка и доступность другого получателя этим не подтверждаются. G-EVENT. |
### `elwark/identity/messaging/v1/messaging_service.proto`

[Исходник](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/messaging/v1/messaging_service.proto).

#### `elwark.identity.messaging.v1.FolioLicenseIssuedV1`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/messaging/v1/messaging_service.proto#L24). Получатели по RPC: `MQ`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.identity.messaging.v1.FolioLicenseIssuedV1.license_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/messaging/v1/messaging_service.proto#L25) | `elwark.common.v1.ResourceId` | `M` | `X` | G-DROP · правило вложенного типа |
| `elwark.identity.messaging.v1.FolioLicenseIssuedV1.product_name` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/messaging/v1/messaging_service.proto#L26) | `string` | `S` | `X` | G-DROP |
| `elwark.identity.messaging.v1.FolioLicenseIssuedV1.major_version` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/messaging/v1/messaging_service.proto#L27) | `int32` | `S` | `X` | G-DROP |

#### `elwark.identity.messaging.v1.FolioLicenseKeyV1`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/messaging/v1/messaging_service.proto#L29). Получатели по RPC: `MQ`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.identity.messaging.v1.FolioLicenseKeyV1.license_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/messaging/v1/messaging_service.proto#L30) | `elwark.common.v1.ResourceId` | `M` | `X` | G-DROP · правило вложенного типа |
| `elwark.identity.messaging.v1.FolioLicenseKeyV1.protected_license_key` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/messaging/v1/messaging_service.proto#L31) | `string` | `S` | `X` | Секрет устаревшего варианта. Ключ в целевом письме, outbox или административном ответе запрещён. G-MSG. |

#### `elwark.identity.messaging.v1.FitSyncAttentionV1`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/messaging/v1/messaging_service.proto#L33). Получатели по RPC: `MQ`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.identity.messaging.v1.FitSyncAttentionV1.connection_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/messaging/v1/messaging_service.proto#L34) | `elwark.common.v1.ResourceId` | `M` | `X` | G-DROP · правило вложенного типа |
| `elwark.identity.messaging.v1.FitSyncAttentionV1.reason_code` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/messaging/v1/messaging_service.proto#L35) | `string` | `S` | `X` | G-DROP |

#### `elwark.identity.messaging.v1.EnqueueMessageRequest`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/messaging/v1/messaging_service.proto#L37). Получатели по RPC: `MQ`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.identity.messaging.v1.EnqueueMessageRequest.account_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/messaging/v1/messaging_service.proto#L38) | `elwark.common.v1.AccountId` | `M` | `MQ` | G-MSG · правило вложенного типа |
| `elwark.identity.messaging.v1.EnqueueMessageRequest.source_message_id` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/messaging/v1/messaging_service.proto#L39) | `string` | `S` | `X` | Старый внешний ID, отдельного поля в целевом контракте нет. G-MSG. |
| `elwark.identity.messaging.v1.EnqueueMessageRequest.idempotency_key` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/messaging/v1/messaging_service.proto#L40) | `string` | `S` | `MQ` | Пара trusted caller/key. Первый принятый запрос выигрывает; повтор доступен до purge строки. Длина, формат ключа и чужой caller — G-MSG. |
| `elwark.identity.messaging.v1.EnqueueMessageRequest.source_occurred_at` | [4](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/messaging/v1/messaging_service.proto#L41) | `google.protobuf.Timestamp` | `M` | `X` | Время источника в старом draft. Целевой `scheduled_at` означает «не раньше» и получает собственное правило presence. G-MSG. |
| `elwark.identity.messaging.v1.EnqueueMessageRequest.channel_code` | [5](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/messaging/v1/messaging_service.proto#L42) | `optional string` | `O` | `MQ` | Подсказка draft; итоговый канал определяет Identity. Допустимый wire channel/hint — G-MSG. |
| `elwark.identity.messaging.v1.EnqueueMessageRequest.folio_license_issued` | [10](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/messaging/v1/messaging_service.proto#L44) | `elwark.identity.messaging.v1.FolioLicenseIssuedV1` | `U (payload)` | `X` | G-DROP · правило вложенного типа |
| `elwark.identity.messaging.v1.EnqueueMessageRequest.folio_license_key` | [11](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/messaging/v1/messaging_service.proto#L45) | `elwark.identity.messaging.v1.FolioLicenseKeyV1` | `U (payload)` | `X` | G-DROP · правило вложенного типа |
| `elwark.identity.messaging.v1.EnqueueMessageRequest.fit_sync_attention` | [12](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/messaging/v1/messaging_service.proto#L46) | `elwark.identity.messaging.v1.FitSyncAttentionV1` | `U (payload)` | `X` | G-DROP · правило вложенного типа |

#### `elwark.identity.messaging.v1.EnqueueMessageResponse`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/messaging/v1/messaging_service.proto#L49). Получатели по RPC: `MC`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.identity.messaging.v1.EnqueueMessageResponse.message_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/messaging/v1/messaging_service.proto#L50) | `elwark.common.v1.ResourceId` | `M` | `MC` | G-MSG · правило вложенного типа |
| `elwark.identity.messaging.v1.EnqueueMessageResponse.status` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/messaging/v1/messaging_service.proto#L51) | `elwark.identity.messaging.v1.MessageStatus` | `S` | `MC` | G-MSG · enum выше |
| `elwark.identity.messaging.v1.EnqueueMessageResponse.accepted_at` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/messaging/v1/messaging_service.proto#L52) | `google.protobuf.Timestamp` | `M` | `MC` | G-MSG |
| `elwark.identity.messaging.v1.EnqueueMessageResponse.expires_at` | [4](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/messaging/v1/messaging_service.proto#L53) | `google.protobuf.Timestamp` | `M` | `X` | Старый срок жизни сообщения; в цели TTL pending отсутствует. G-MSG. |
| `elwark.identity.messaging.v1.EnqueueMessageResponse.replayed` | [5](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/messaging/v1/messaging_service.proto#L54) | `bool` | `S` | `MC` | G-MSG |

#### `elwark.identity.messaging.v1.GetMessageStatusRequest`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/messaging/v1/messaging_service.proto#L56). Получатели по RPC: `MQ`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.identity.messaging.v1.GetMessageStatusRequest.message_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/messaging/v1/messaging_service.proto#L57) | `elwark.common.v1.ResourceId` | `M` | `MQ` | G-MSG · правило вложенного типа |

#### `elwark.identity.messaging.v1.GetMessageStatusResponse`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/messaging/v1/messaging_service.proto#L59). Получатели по RPC: `MC`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.identity.messaging.v1.GetMessageStatusResponse.message_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/messaging/v1/messaging_service.proto#L60) | `elwark.common.v1.ResourceId` | `M` | `MC` | G-MSG · правило вложенного типа |
| `elwark.identity.messaging.v1.GetMessageStatusResponse.status` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/messaging/v1/messaging_service.proto#L61) | `elwark.identity.messaging.v1.MessageStatus` | `S` | `MC` | G-MSG · enum выше |
| `elwark.identity.messaging.v1.GetMessageStatusResponse.error_code` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/messaging/v1/messaging_service.proto#L62) | `optional string` | `O` | `MC` | Старое поле ошибки; после удаления нет сохранённого failed result. Состав безопасного ответа — G-MSG. |
| `elwark.identity.messaging.v1.GetMessageStatusResponse.updated_at` | [4](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/messaging/v1/messaging_service.proto#L63) | `google.protobuf.Timestamp` | `M` | `MC` | G-MSG |
| `elwark.identity.messaging.v1.GetMessageStatusResponse.channel_code` | [5](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/messaging/v1/messaging_service.proto#L64) | `optional string` | `O` | `MC` | Код канала черновика. Состав нового безопасного ответа и wire mapping — G-MSG. |

#### `elwark.identity.messaging.v1.CancelMessageRequest`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/messaging/v1/messaging_service.proto#L66). Получатели по RPC: `X`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.identity.messaging.v1.CancelMessageRequest.message_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/messaging/v1/messaging_service.proto#L67) | `elwark.common.v1.ResourceId` | `M` | `X` | G-DROP · правило вложенного типа |
| `elwark.identity.messaging.v1.CancelMessageRequest.mutation` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/messaging/v1/messaging_service.proto#L68) | `elwark.common.v1.MutationContext` | `M` | `X` | G-DROP · правило вложенного типа |

#### `elwark.identity.messaging.v1.CancelMessageResponse`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/messaging/v1/messaging_service.proto#L70). Получатели по RPC: `X`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.identity.messaging.v1.CancelMessageResponse.message_id` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/messaging/v1/messaging_service.proto#L71) | `elwark.common.v1.ResourceId` | `M` | `X` | G-DROP · правило вложенного типа |
| `elwark.identity.messaging.v1.CancelMessageResponse.status` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/messaging/v1/messaging_service.proto#L72) | `elwark.identity.messaging.v1.MessageStatus` | `S` | `X` | G-DROP · enum выше |
| `elwark.identity.messaging.v1.CancelMessageResponse.replayed` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/messaging/v1/messaging_service.proto#L73) | `bool` | `S` | `X` | G-DROP |
### `elwark/identity/security/v1/staff_authorization_service.proto`

[Исходник](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/security/v1/staff_authorization_service.proto).

#### `elwark.identity.security.v1.AuthorizeOperationRequest`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/security/v1/staff_authorization_service.proto#L14). Получатели по RPC: `IA`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.identity.security.v1.AuthorizeOperationRequest.operator_access_token` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/security/v1/staff_authorization_service.proto#L15) | `string` | `S` | `IA` · проверка staff proof | Секрет только для проверки в Identity по закрытому каналу. Не выдавать в ответе, браузерном DTO или логах. G-STAFF. |
| `elwark.identity.security.v1.AuthorizeOperationRequest.permission` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/security/v1/staff_authorization_service.proto#L16) | `string` | `S` | `IA` | Поле прежней матрицы. Identity проверяет admission/session/UV, продукт сопоставляет локальное разрешение. G-STAFF. |
| `elwark.identity.security.v1.AuthorizeOperationRequest.mutation_id` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/security/v1/staff_authorization_service.proto#L17) | `string` | `S` | `IA` | G-STAFF |
| `elwark.identity.security.v1.AuthorizeOperationRequest.operation_hash` | [4](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/security/v1/staff_authorization_service.proto#L18) | `string` | `S` | `IA` | Связь конкретной операции с проверкой в прежнем проекте. Канонизация и целевая форма — G-STAFF. |

#### `elwark.identity.security.v1.AuthorizeOperationResponse`

[Объявление](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/security/v1/staff_authorization_service.proto#L21). Получатели по RPC: `ST`. Ограничения отдельных полей указаны ниже.

| Поле | № | Тип | Присутствие | Получатель | Ограничение или пробел |
| --- | --- | --- | --- | --- | --- |
| `elwark.identity.security.v1.AuthorizeOperationResponse.allowed` | [1](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/security/v1/staff_authorization_service.proto#L22) | `bool` | `S` | `ST` | Неактивный оператор у допустимого вызывающего получает `false`; ошибки auth/caller отдельными gRPC status, сбой → отказ. G-STAFF. |
| `elwark.identity.security.v1.AuthorizeOperationResponse.decision_id` | [2](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/security/v1/staff_authorization_service.proto#L23) | `elwark.common.v1.ResourceId` | `M` | `ST` | Корреляция с журналом Backoffice, доступна доверенному backend. |
| `elwark.identity.security.v1.AuthorizeOperationResponse.account_id` | [3](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/security/v1/staff_authorization_service.proto#L24) | `elwark.common.v1.AccountId` | `M` | `ST` | G-STAFF · правило вложенного типа |
| `elwark.identity.security.v1.AuthorizeOperationResponse.staff_session_id` | [4](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/security/v1/staff_authorization_service.proto#L25) | `elwark.common.v1.ResourceId` | `M` | `ST` | Корреляция защищённой auth-сессии; отдельную таблицу сеансов draft не утверждает. |
| `elwark.identity.security.v1.AuthorizeOperationResponse.permissions_revision` | [5](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/security/v1/staff_authorization_service.proto#L26) | `int64` | `S` | `ST` | Draft ревизии staff permissions. Целевой смысл при локальных product permissions — G-STAFF. |
| `elwark.identity.security.v1.AuthorizeOperationResponse.decided_at` | [6](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/security/v1/staff_authorization_service.proto#L27) | `google.protobuf.Timestamp` | `M` | `ST` | G-STAFF |
| `elwark.identity.security.v1.AuthorizeOperationResponse.error_code` | [7](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/security/v1/staff_authorization_service.proto#L28) | `optional string` | `O` | `ST` | G-STAFF |

[master]: ../../../ELWARK-MIGRATION.md
[policy]: ../../../Elwark.Identity/docs/superpowers/specs/2026-11-29-grpc-api-catalog.md
[contract-gaps]: ../USER-DATA-CONTRACT-GAPS.md
[audit]: ../../../ELWARK-MIGRATION.md#27-audit
[decisions]: ../../../Elwark.Folio/docs/product/07-owner-decisions.md#m00-completion-decisions
[billing]: ../../../Elwark.Billing/docs/implementation/consumer-inventory.md#target
[folio-parity]: ../../../Elwark.Backoffice/docs/implementation/folio-parity.md#folio-gaps
