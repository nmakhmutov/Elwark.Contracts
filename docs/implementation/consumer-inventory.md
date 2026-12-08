# K0. Карта RPC, потребителей и целевых соответствий

**Инвентарь K0/M00 выполнен.** Исходный срез Contracts `099493bba56a23b7ec209eea0bf7880a11dbbd1b`,
чистое рабочее дерево, `VERSION` 1.0.0, локальных тегов нет. Зафиксированы 27 proto и 94 уникальных RPC.
Запись в таблице подтверждает декларацию в исходном срезе; ссылки на proto закреплены на его коммите. Текущие REST/HTTPS, провайдеры и фоновые операции
подтверждаются каноническими картами. Схемы и реализации целевых вызовов принимаются на своих этапах.
[Поля и безопасная выдача](rpc-semantics.md), [O0](environment-inventory.md), [§4.1 мастера][master].

## Срез и доказательства

Сверены исходные `.proto`, дескриптор из локального уже имеющегося `protoc`, заголовки с полными именами из
каталога, канонические карты действий, O0 и решения владельцев. Входы и отпечатки описаны ниже.
`REMOVED` означает утверждённое исключение с будущим шагом удаления. Декларации этого среза сохранены.
`TODO` означает определённую цель без приёмки реализации. `PARTIAL` в строках относится к оставшейся
сверке или проектированию интерфейса указанного будущего шага. Цель или основание исключения установлены.
M01 фиксирует точные схемы, scopes, аудитории, семантику и совместимость схем для выпуска.

## RPC из текущих схем


### elwark.communication.v1.MessageDeliveryAuthorizationService


| Идентификатор и объявление | Стороны или прежний источник | Цель, владелец и права | Действие · шаг · статус |
| --- | --- | --- | --- |
| [`elwark.communication.v1.MessageDeliveryAuthorizationService/CheckDelivery`](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/communication/v1/message_delivery_authorization_service.proto#L10) | Identity → принимающий продукт, устаревший callback. [fit.draft.check-delivery][fit] | Производитель контента сам проверяет свои ресурсы до постановки, Identity выбирает контакт и доставляет. Целевого scope нет. [§2.2/§2.5/§4.1][master]. | удаляется · M01 K1.1 · `REMOVED` |

### elwark.fit.admin.v1.OperationsService

Черновой caller — Backoffice.Server → Fit. Текущего Operations runtime нет. Владелец метаданных и локальных операций — Fit. [BO.TGT.FIT][bo], [H3][fit].

| Идентификатор и объявление | Стороны или прежний источник | Цель, владелец и права | Действие · шаг · статус |
| --- | --- | --- | --- |
| [`elwark.fit.admin.v1.OperationsService/GetConnection`](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/fit/admin/v1/operations_service.proto#L13) | [fit.operations.connections.get][fit] | Операционные метаданные подключения. `fit.viewer` или `fit.admin`, локальное `fit.operations.read`. | остаётся · M09 H3/B7 · `TODO` |
| [`elwark.fit.admin.v1.OperationsService/GetProvider`](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/fit/admin/v1/operations_service.proto#L18) | [fit.operations.providers.get][fit] | Безопасные метаданные выбранного провайдера. `fit.viewer` или `fit.admin`, локальное `fit.operations.read`. | остаётся · M09 H3/B7 · `TODO` |
| [`elwark.fit.admin.v1.OperationsService/GetSyncJob`](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/fit/admin/v1/operations_service.proto#L15) | [fit.operations.jobs.get][fit] | Безопасный статус задания. `fit.viewer` или `fit.admin`, локальное `fit.operations.read`. | остаётся · M09 H3/B7 · `TODO` |
| [`elwark.fit.admin.v1.OperationsService/ListAuditEvents`](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/fit/admin/v1/operations_service.proto#L19) | [fit.draft.operations.audit][fit] | Backoffice.Server, собственная БД и HTTPS, хранение 90 дней. Журнал и «Activity» видят только управляющие роли своего сервиса. Целевого product RPC и scope нет. [BO.TGT.AUDIT][bo], [Мастер §2.7][audit], [§4.1][master]. `fit.audit.read` снимается. | удаляется · M01 K1.1/M07 B3 · `REMOVED` |
| [`elwark.fit.admin.v1.OperationsService/ListConnections`](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/fit/admin/v1/operations_service.proto#L12) | [fit.operations.connections.list][fit] | Постраничный список подключений. `fit.viewer` или `fit.admin`, локальное `fit.operations.read`. | остаётся · M09 H3/B7 · `TODO` |
| [`elwark.fit.admin.v1.OperationsService/ListProviders`](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/fit/admin/v1/operations_service.proto#L17) | [fit.operations.providers.list][fit] | Список провайдеров и возможностей. `fit.viewer` или `fit.admin`, локальное `fit.operations.read`. | остаётся · M09 H3/B7 · `TODO` |
| [`elwark.fit.admin.v1.OperationsService/ListSyncJobs`](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/fit/admin/v1/operations_service.proto#L14) | [fit.operations.jobs.list][fit] | Список заданий синхронизации. `fit.viewer` или `fit.admin`, локальное `fit.operations.read`. | остаётся · M09 H3/B7 · `TODO` |
| [`elwark.fit.admin.v1.OperationsService/RetrySyncJob`](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/fit/admin/v1/operations_service.proto#L16) | [fit.operations.jobs.retry][fit] | Повтор задания, проверка `connection_revision` (метка времени `updated_at`, которую клиент видел при чтении; счётчика нет; несовпадение → ABORTED)/generation и идемпотентности. `fit.admin`, fresh UV, локальное `fit.sync.retry`. | остаётся · M09 H3/B7 · `TODO` |

### elwark.folio.admin.v1.AuditService

Черновой caller — Backoffice.Server, принимающая сторона и исходный доменный владелец — Folio. Действующий вызов использует Folio React admin → REST Folio. Права и инварианты исходных HTTP приведены в B0. [FOLIO.TARGET.ADMIN][fol], [BO.TGT.FOLIO][bo].

| Идентификатор и объявление | Стороны или прежний источник | Цель, владелец и права | Действие · шаг · статус |
| --- | --- | --- | --- |
| [`elwark.folio.admin.v1.AuditService/ListAuditEvents`](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/audit_service.proto#L12) | [FOLIO.HTTP · GET /admin/v1/audit-events][folpar] | Backoffice.Server, собственная БД и HTTPS, хранение 90 дней. Журнал и «Activity» видят только управляющие роли своего сервиса. Целевого product RPC и scope нет. [BO.TGT.AUDIT][bo], [Мастер §2.7][audit], [§4.1][master]. | удаляется · M01 K1.1/M07 B3 · `REMOVED` |

### elwark.folio.admin.v1.CatalogService

Черновой caller — Backoffice.Server, принимающая сторона и исходный доменный владелец — Folio. Действующий вызов использует Folio React admin → REST Folio. Права и инварианты исходных HTTP приведены в B0. [FOLIO.TARGET.ADMIN][fol], [BO.TGT.FOLIO][bo].

| Идентификатор и объявление | Стороны или прежний источник | Цель, владелец и права | Действие · шаг · статус |
| --- | --- | --- | --- |
| [`elwark.folio.admin.v1.CatalogService/CreatePrice`](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/catalog_service.proto#L17) | [FOLIO.HTTP · POST /admin/v1/products/{id}/prices][folpar] | Создание цены предложения у Billing. Backoffice.Server → Billing `OperationsService`. Запись — `billing.admin`. [BILL-07][billing], [F-GAP-BILLING][folpar]. Схема K1.4. | переносится · M01 удаление/M09B L6 · `TODO` |
| [`elwark.folio.admin.v1.CatalogService/DeletePrice`](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/catalog_service.proto#L19) | [FOLIO.HTTP · DELETE /admin/v1/prices/{id}][folpar] | Удаление цены у Billing с защитой данных исторического заказа. Backoffice.Server → Billing `OperationsService`. Запись — `billing.admin`. [BILL-07][billing], [F-GAP-BILLING][folpar]. Форма сохранения данных проверяется на K1.4/L6/B6a. | переносится · M01 удаление/M09B L6 · `TODO` |
| [`elwark.folio.admin.v1.CatalogService/GetPrice`](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/catalog_service.proto#L16) | [FOLIO.HTTP · GET /admin/v1/prices/{id}][folpar] | Карточка цены. Backoffice.Server → Billing `OperationsService`. Читают `billing.viewer` и `billing.admin`. [BILL-07][billing]. Схема K1.4. | переносится · M01 удаление/M09B L6 · `TODO` |
| [`elwark.folio.admin.v1.CatalogService/GetProduct`](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/catalog_service.proto#L13) | [FOLIO.HTTP · GET /admin/v1/products/{id}][folpar] | Детали каталога без прайса Billing. Folio, `folio.viewer`/`folio.admin` по локальной матрице, machine scope K1.1. | заменяется · M01/M08 B5 · `TODO` |
| [`elwark.folio.admin.v1.CatalogService/ListPrices`](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/catalog_service.proto#L15) | [FOLIO.HTTP · GET /admin/v1/prices][folpar] | Просмотр цен. Backoffice.Server → Billing `OperationsService`. Читают `billing.viewer` и `billing.admin`. Сохранить исходные фильтры `provider_id`/`item_id` с совпадением одной привязки при проверке K1.4/L6/B6a. [F-GAP-BILLING][folpar], [BILL-07][billing]. | переносится · M01 удаление/M09B L6 · `TODO` |
| [`elwark.folio.admin.v1.CatalogService/ListProducts`](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/catalog_service.proto#L12) | [FOLIO.HTTP · GET /admin/v1/products][folpar] | Метаданные продукта без валюты/цен. Folio, `folio.viewer`/`folio.admin` по локальной матрице, machine scope K1.1. | заменяется · M01/M08 B5 · `TODO` |
| [`elwark.folio.admin.v1.CatalogService/UpdatePrice`](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/catalog_service.proto#L18) | [FOLIO.HTTP · PATCH /admin/v1/prices/{id}][folpar] | Изменение цены у Billing с сохранением снимка созданного checkout и непрерывности маршрутизации активной цены. Backoffice.Server → Billing `OperationsService`. Запись — `billing.admin`. [BILL-07][billing], [F-GAP-BILLING][folpar]. Схема K1.4. | переносится · M01 удаление/M09B L6 · `TODO` |
| [`elwark.folio.admin.v1.CatalogService/UpdateProduct`](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/catalog_service.proto#L14) | [FOLIO.HTTP · PATCH /admin/v1/products/{id}][folpar] | Настройка default seats остаётся в Folio, `folio.admin` и свежий UV для опасной записи. Цены и валюты принадлежат Billing. [F-GAP-BILLING][folpar], [BILL-07][billing]. Схема и машинное право K1.1. | заменяется · M01/M08 B5/M09B L6 · `TODO` |

### elwark.folio.admin.v1.CommerceService

Черновой caller — Backoffice.Server, принимающая сторона и исходный доменный владелец — Folio. Действующий вызов использует Folio React admin → REST Folio. Права и инварианты исходных HTTP приведены в B0. [FOLIO.TARGET.ADMIN][fol], [BO.TGT.FOLIO][bo].

| Идентификатор и объявление | Стороны или прежний источник | Цель, владелец и права | Действие · шаг · статус |
| --- | --- | --- | --- |
| [`elwark.folio.admin.v1.CommerceService/GetOrder`](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/commerce_service.proto#L12) | [FOLIO.HTTP · GET /admin/v1/orders/{id}][folpar] | Карточка заказа с разрешёнными полями. Backoffice.Server → Billing `OperationsService`. Читают `billing.viewer` и `billing.admin`. [BILL-09][billing]. Форма выдачи K1.4/L6. | переносится · M01 удаление/M06 S1/M09B L6 · `TODO` |
| [`elwark.folio.admin.v1.CommerceService/ListOrders`](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/commerce_service.proto#L11) | [FOLIO.HTTP · GET /admin/v1/orders][folpar] | Чтение заказов с проверкой исходных сводных сумм по валютам и статусам для всей выдачи. Backoffice.Server → Billing `OperationsService`. Читают `billing.viewer` и `billing.admin`. K1.4/L6/B6a проверяют эквивалентность. [F-GAP-BILLING][folpar], [BILL-09][billing]. | переносится · M01 удаление/M06 S1/M09B L6 · `TODO` |
| [`elwark.folio.admin.v1.CommerceService/ListPaymentEvents`](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/commerce_service.proto#L13) | [FOLIO.HTTP · GET /admin/v1/payments/events][folpar] | Безопасные нормализованные сведения о событиях оплаты. Backoffice.Server → Billing `OperationsService`. Читают `billing.viewer` и `billing.admin`. [BILL-09][billing]. Форму RPC согласуют на K1.4/L6. | переносится · M01 удаление/M06 S1/M09B L6 · `TODO` |
| [`elwark.folio.admin.v1.CommerceService/ListPaymentProviders`](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/commerce_service.proto#L14) | [FOLIO.HTTP · GET /admin/v1/payments/providers][folpar] | Безопасные метаданные провайдеров. Backoffice.Server → Billing `OperationsService`. Читают `billing.viewer` и `billing.admin`. Fake включается только конфигурацией. [BILL-08][billing]. Форма выдачи K1.4/L6. | переносится · M01 удаление/M06 S1/M09B L6 · `TODO` |
| [`elwark.folio.admin.v1.CommerceService/ListPaymentRoutingRules`](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/commerce_service.proto#L15) | [FOLIO.HTTP · GET /admin/v1/payments/routing-rules][folpar] | Состояние и маршрутизация провайдеров, включая поддерживаемые валюты, включение и приоритет. Backoffice.Server → Billing `OperationsService`. Читают `billing.viewer` и `billing.admin`. K1.4/L6/B6a проверяют эквивалентность прежних условий, включая вес, без предписания нового поля. [F-GAP-BILLING][folpar], [BILL-08][billing]. | переносится · M01 удаление/M06 S1/M09B L6 · `TODO` |

### elwark.folio.admin.v1.FeatureFlagService

Черновой caller — Backoffice.Server, принимающая сторона и исходный доменный владелец — Folio. Действующий вызов использует Folio React admin → REST Folio. Права и инварианты исходных HTTP приведены в B0. [FOLIO.TARGET.ADMIN][fol], [BO.TGT.FOLIO][bo].

| Идентификатор и объявление | Стороны или прежний источник | Цель, владелец и права | Действие · шаг · статус |
| --- | --- | --- | --- |
| [`elwark.folio.admin.v1.FeatureFlagService/CreateFlag`](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/feature_flag_service.proto#L14) | [FOLIO.HTTP · POST /admin/v1/feature-flags][folpar] | Создание флага продукта. Folio, `folio.admin` и свежий UV для опасной записи, точное разрешение K1.1. | заменяется · M08 B5 · `TODO` |
| [`elwark.folio.admin.v1.FeatureFlagService/DeleteFlag`](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/feature_flag_service.proto#L16) | [FOLIO.HTTP · DELETE /admin/v1/feature-flags/{id}][folpar] | Удаление без висящих ссылок групп/правил. Folio, `folio.admin` и свежий UV для опасной записи, точное разрешение K1.1. | заменяется · M08 B5 · `TODO` |
| [`elwark.folio.admin.v1.FeatureFlagService/GetFlag`](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/feature_flag_service.proto#L13) | [FOLIO.HTTP · GET /admin/v1/feature-flags/{id}][folpar] | Карточка флага. Folio, `folio.viewer`/`folio.admin` по локальной матрице, machine scope K1.1. | заменяется · M08 B5 · `TODO` |
| [`elwark.folio.admin.v1.FeatureFlagService/ListFlags`](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/feature_flag_service.proto#L12) | [FOLIO.HTTP · GET /admin/v1/feature-flags][folpar] | Список флагов с продуктовой фильтрацией. Folio, `folio.viewer`/`folio.admin` по локальной матрице, machine scope K1.1. | заменяется · M08 B5 · `TODO` |
| [`elwark.folio.admin.v1.FeatureFlagService/UpdateFlag`](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/feature_flag_service.proto#L15) | [FOLIO.HTTP · PATCH /admin/v1/feature-flags/{id}][folpar] | Правка метаданных флага; ID/продукт неизменны. Folio, `folio.admin` и свежий UV для опасной записи, точное разрешение K1.1. | заменяется · M08 B5 · `TODO` |

### elwark.folio.admin.v1.LicenseGroupService

Черновой caller — Backoffice.Server, принимающая сторона и исходный доменный владелец — Folio. Действующий вызов использует Folio React admin → REST Folio. Права и инварианты исходных HTTP приведены в B0. [FOLIO.TARGET.ADMIN][fol], [BO.TGT.FOLIO][bo].

| Идентификатор и объявление | Стороны или прежний источник | Цель, владелец и права | Действие · шаг · статус |
| --- | --- | --- | --- |
| [`elwark.folio.admin.v1.LicenseGroupService/CreateGroup`](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_group_service.proto#L14) | [FOLIO.HTTP · POST /admin/v1/license-groups][folpar] | Создание правил в продукте. Folio, `folio.admin` и свежий UV для опасной записи, точное разрешение K1.1. | заменяется · M08 B5 · `TODO` |
| [`elwark.folio.admin.v1.LicenseGroupService/DeleteGroup`](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_group_service.proto#L16) | [FOLIO.HTTP · DELETE /admin/v1/license-groups/{id}][folpar] | Удаление неиспользуемой группы. Folio, `folio.admin` и свежий UV для опасной записи, точное разрешение K1.1. | заменяется · M08 B5 · `TODO` |
| [`elwark.folio.admin.v1.LicenseGroupService/GetGroup`](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_group_service.proto#L13) | [FOLIO.HTTP · GET /admin/v1/license-groups/{id}][folpar] | Карточка группы и правил. Folio, `folio.viewer`/`folio.admin` по локальной матрице, machine scope K1.1. | заменяется · M08 B5 · `TODO` |
| [`elwark.folio.admin.v1.LicenseGroupService/ListGroups`](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_group_service.proto#L12) | [FOLIO.HTTP · GET /admin/v1/license-groups][folpar] | Список продуктовых групп. Folio, `folio.viewer`/`folio.admin` по локальной матрице, machine scope K1.1. | заменяется · M08 B5 · `TODO` |
| [`elwark.folio.admin.v1.LicenseGroupService/UpdateGroup`](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_group_service.proto#L15) | [FOLIO.HTTP · PATCH /admin/v1/license-groups/{id}][folpar] | Изменение названия и правил продукта. Folio, `folio.admin` и свежий UV для опасной записи, точное разрешение K1.1. | заменяется · M08 B5 · `TODO` |

### elwark.folio.admin.v1.LicenseService

Черновой caller — Backoffice.Server, принимающая сторона и исходный доменный владелец — Folio. Действующий вызов использует Folio React admin → REST Folio. Права и инварианты исходных HTTP приведены в B0. [FOLIO.TARGET.ADMIN][fol], [BO.TGT.FOLIO][bo].

| Идентификатор и объявление | Стороны или прежний источник | Цель, владелец и права | Действие · шаг · статус |
| --- | --- | --- | --- |
| [`elwark.folio.admin.v1.LicenseService/AssignLicenseGroup`](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_service.proto#L15) | [FOLIO.HTTP · PUT /admin/v1/licenses/{id}/group][folpar] | Привязка одной группы того же продукта. Folio, `folio.admin` и свежий UV для опасной записи, точное разрешение K1.1. | заменяется · M08/B4 · `TODO` |
| [`elwark.folio.admin.v1.LicenseService/ClearFeatureOverride`](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_service.proto#L18) | [FOLIO.HTTP · DELETE /admin/v1/licenses/{id}/feature-overrides/{flag}][folpar] | Снять индивидуальное правило, восстановив наследование. Folio, `folio.admin` и свежий UV для опасной записи, точное разрешение K1.1. | заменяется · M08/B4 · `TODO` |
| [`elwark.folio.admin.v1.LicenseService/GetLicense`](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_service.proto#L12) | [FOLIO.HTTP · GET /admin/v1/licenses/{id}][folpar] | Карточка лицензии без ключей и контактов. Folio, `folio.viewer`/`folio.admin` по локальной матрице, machine scope K1.1. | заменяется · M08 B4 · `TODO` |
| [`elwark.folio.admin.v1.LicenseService/IssueGift`](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_service.proto#L13) | [FOLIO.HTTP · POST /admin/v1/licenses/gifts][folpar] · [FOLIO.ISSUE.GIFT, FOLIO.MAIL.GIFT][fol] | M08: Folio сверяет зарегистрированный AccountId через Identity AccountRead, идемпотентно создаёт локальный аккаунт и сохраняет outbox. Folio, `folio.admin` и свежий UV для опасной записи, точное разрешение K1.1. | заменяется · M06 S4/M08 F2/B4 · `TODO` |
| [`elwark.folio.admin.v1.LicenseService/ListDeviceActivations`](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_service.proto#L20) | [FOLIO.HTTP · GET /admin/v1/licenses/{id}/device-activations][folpar] | Метаданные устройств без ключей, совместить с v1. Folio, `folio.viewer`/`folio.admin` по локальной матрице, machine scope K1.1. | заменяется · M06 S10/M08 B4 · `TODO` |
| [`elwark.folio.admin.v1.LicenseService/ListFeatureOverrides`](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_service.proto#L16) | [FOLIO.HTTP · GET /admin/v1/licenses/{id}/feature-overrides][folpar] | Чтение разреженных правил лицензии. Folio, `folio.viewer`/`folio.admin` по локальной матрице, machine scope K1.1. | заменяется · M08/B4 · `TODO` |
| [`elwark.folio.admin.v1.LicenseService/ListLicenses`](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_service.proto#L11) | [FOLIO.HTTP · GET /admin/v1/licenses][folpar] | Список лицензий, целевые фильтры без email. Folio, `folio.viewer`/`folio.admin` по локальной матрице, machine scope K1.1. | заменяется · M08 B4 · `TODO` |
| [`elwark.folio.admin.v1.LicenseService/ListValidationEvents`](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_service.proto#L21) | [FOLIO.HTTP · GET /admin/v1/licenses/{id}/validation-events][folpar] | S10 заменяет историю проверок устройствами конкретной лицензии с последней версией и временем. История активаций отдельна. `folio.viewer` и `folio.admin` читают безопасные поля без ключей и replay-идентификаторов. Форма RPC и пагинация — K1.1. [F-GAP-VALIDATIONS](../../../Elwark.Backoffice/docs/implementation/folio-parity.md#f-gap-validations). | заменяется · M01/K1.1, M06/S10, M08/B4 · `TODO` |
| [`elwark.folio.admin.v1.LicenseService/PreviewFeatureAccess`](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_service.proto#L19) | [FOLIO.HTTP · GET /admin/v1/licenses/{id}/features][folpar] | Предпросмотр по допустимой версии, каналу и правилам. Folio, `folio.viewer`/`folio.admin` по локальной матрице, machine scope K1.1. | заменяется · M08/B4 · `TODO` |
| [`elwark.folio.admin.v1.LicenseService/RevokeLicense`](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_service.proto#L14) | [FOLIO.HTTP · PATCH /admin/v1/licenses/{id}][folpar] | Отзыв и безопасная причина, без повторного выпуска ключа. Folio, `folio.admin` и свежий UV для опасной записи, точное разрешение K1.1. | заменяется · M08 B4 · `TODO` |
| [`elwark.folio.admin.v1.LicenseService/SetFeatureOverride`](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/license_service.proto#L17) | [FOLIO.HTTP · PUT /admin/v1/licenses/{id}/feature-overrides/{flag}][folpar] | Запись явного разрешения или запрета. Folio, `folio.admin` и свежий UV для опасной записи, точное разрешение K1.1. | заменяется · M08/B4 · `TODO` |

### elwark.folio.admin.v1.OverviewService

Черновой caller — Backoffice.Server, принимающая сторона и исходный доменный владелец — Folio. Действующий вызов использует Folio React admin → REST Folio. Права и инварианты исходных HTTP приведены в B0. [FOLIO.TARGET.ADMIN][fol], [BO.TGT.FOLIO][bo].

| Идентификатор и объявление | Стороны или прежний источник | Цель, владелец и права | Действие · шаг · статус |
| --- | --- | --- | --- |
| [`elwark.folio.admin.v1.OverviewService/GetOverview`](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/overview_service.proto#L8) | [FOLIO.HTTP · GET /admin/v1/overview][folpar] | Безопасные агрегаты Folio по лицензиям, устройствам и релизам, включая статистику версий. `folio.viewer` и `folio.admin` читают Folio. Заказы читают в Billing, сотрудников — через Identity и Backoffice со своими правами. Плитки старого replay-хранилища исключены. [F-GAP-OVERVIEW](../../../Elwark.Backoffice/docs/implementation/folio-parity.md#f-gap-overview). Схема и machine scope K1.1. | заменяется · M01/M08 B5 · `TODO` |

### elwark.folio.admin.v1.ProductAccountService

Черновой caller — Backoffice.Server, принимающая сторона и исходный доменный владелец — Folio. Действующий вызов использует Folio React admin → REST Folio. Права и инварианты исходных HTTP приведены в B0. [FOLIO.TARGET.ADMIN][fol], [BO.TGT.FOLIO][bo].

| Идентификатор и объявление | Стороны или прежний источник | Цель, владелец и права | Действие · шаг · статус |
| --- | --- | --- | --- |
| [`elwark.folio.admin.v1.ProductAccountService/GetAccount`](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/product_account_service.proto#L12) | [FOLIO.HTTP · GET /admin/v1/accounts/{id}][folpar] | Локальная карточка и права Folio, общий профиль Identity; точное разделение открыто. Folio, `folio.viewer`/`folio.admin` по локальной матрице, machine scope K1.1. | заменяется · M01 K1.1/M08 B6 · `PARTIAL` |
| [`elwark.folio.admin.v1.ProductAccountService/ListAccountLicenses`](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/product_account_service.proto#L13) | [FOLIO.HTTP · GET /admin/v1/accounts/{id}/licenses][folpar] | Лицензии локального AccountId Folio, необходимость отдельного RPC открыта. Folio, `folio.viewer`/`folio.admin` по локальной матрице, machine scope K1.1. | заменяется · M01 K1.1/M08 B6 · `PARTIAL` |
| [`elwark.folio.admin.v1.ProductAccountService/ListAccounts`](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/product_account_service.proto#L11) | [FOLIO.HTTP · GET /admin/v1/accounts][folpar] | Локальный список Folio без email; форма gRPC и поиск открыты. Folio, `folio.viewer`/`folio.admin` по локальной матрице, machine scope K1.1. | заменяется · M01 K1.1/M08 B6 · `PARTIAL` |
| [`elwark.folio.admin.v1.ProductAccountService/SetProductAccess`](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/product_account_service.proto#L14) | [FOLIO.HTTP · PATCH /admin/v1/accounts/{id}][folpar] | Право входа в Folio локальное, staff role — отдельно в Identity. Folio, `folio.admin` и свежий UV для опасной записи, точное разрешение K1.1. | заменяется · M01 K1.1/M08 B6 · `PARTIAL` |

### elwark.folio.admin.v1.ReleaseService

Черновой caller — Backoffice.Server, принимающая сторона и исходный доменный владелец — Folio. Действующий вызов использует Folio React admin → REST Folio. Права и инварианты исходных HTTP приведены в B0. [FOLIO.TARGET.ADMIN][fol], [BO.TGT.FOLIO][bo].

| Идентификатор и объявление | Стороны или прежний источник | Цель, владелец и права | Действие · шаг · статус |
| --- | --- | --- | --- |
| [`elwark.folio.admin.v1.ReleaseService/GetRelease`](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/release_service.proto#L12) | [FOLIO.HTTP · GET /admin/v1/releases/{id}][folpar] | Карточка релиза и артефакты без credential и статуса регистрации OHTTP. `folio.viewer` и `folio.admin` читают. [F-GAP-DESKTOP](../../../Elwark.Backoffice/docs/implementation/folio-parity.md#f-gap-desktop). Machine scope K1.1. | заменяется · M01/M06 S10/M08 B5 · `TODO` |
| [`elwark.folio.admin.v1.ReleaseService/ListArtifacts`](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/release_service.proto#L13) | [FOLIO.HTTP · GET /admin/v1/releases/artifacts][folpar] | Метаданные артефактов; формат и видимость object key — G-FOLIO. Folio, `folio.viewer`/`folio.admin` по локальной матрице, machine scope K1.1. | заменяется · M08 B5 · `TODO` |
| [`elwark.folio.admin.v1.ReleaseService/ListDesktopRegistrations`](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/release_service.proto#L15) | [FOLIO.HTTP · GET /admin/v1/desktop-api/registrations][folpar] | Регистрации ключей версий OHTTP и статусы prepared/registered/revoked исключены по S10. Устройства лицензии — отдельный сценарий. Целевого RPC и разрешения нет. [F-GAP-DESKTOP](../../../Elwark.Backoffice/docs/implementation/folio-parity.md#f-gap-desktop). | удаляется · M01/M06 S10/M08 B5 · `REMOVED` |
| [`elwark.folio.admin.v1.ReleaseService/ListReleases`](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/release_service.proto#L11) | [FOLIO.HTTP · GET /admin/v1/releases][folpar] | Чтение метаданных релизов; публикация остаётся у подписанного CLI. Folio, `folio.viewer`/`folio.admin` по локальной матрице, machine scope K1.1. | заменяется · M08 B5 · `TODO` |
| [`elwark.folio.admin.v1.ReleaseService/ListStorageCleanup`](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/folio/admin/v1/release_service.proto#L14) | [FOLIO.HTTP · GET /admin/v1/releases/storage-cleanup][folpar] | Метаданные очереди очистки артефактов; утверждённый состав ответа открыт. Folio, `folio.viewer`/`folio.admin` по локальной матрице, machine scope K1.1. | заменяется · M01/M08 B5 · `PARTIAL` |

### elwark.identity.accounts.v1.AccountReadService


| Идентификатор и объявление | Стороны или прежний источник | Цель, владелец и права | Действие · шаг · статус |
| --- | --- | --- | --- |
| [`elwark.identity.accounts.v1.AccountReadService/BatchGetAccounts`](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/accounts/v1/account_read_service.proto#L12) | [R02][identity]. [fit.draft.account-read-extra][fit]. [T04, G11][identity]. Продукт → Identity.Api, AccountRead | Пакетное чтение ≤100. `identity-accounts` / `identity.accounts.read` по каталогу, вызывающий проверяет локальную принадлежность. Конкретный потребитель Fit не подтверждён. Регистрация вызывающего по фактической потребности — K1.1/H1–H2. | остаётся · M01/M03 · `TODO` |
| [`elwark.identity.accounts.v1.AccountReadService/GetAccount`](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/accounts/v1/account_read_service.proto#L11) | [R01][identity]. [FOLIO.TARGET.ACCOUNTREAD][fol]. [fit.identity.account-read][fit]. [P01, T04][identity]. Продукт → Identity.Api, AccountRead | Безопасное чтение AccountId/профиля. Подтверждена планируемая строка Fit H1. Проект `identity-accounts` / `identity.accounts.read`. Caller проверяет local ownership. | остаётся · M03/M06/M09 · `TODO` |
| [`elwark.identity.accounts.v1.AccountReadService/GetAccountState`](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/accounts/v1/account_read_service.proto#L13) | [R03][identity]. [fit.draft.account-read-extra][fit]. [P02, T04, G11][identity]. Продукт → Identity.Api, AccountRead | Безопасные state/`updated_at`. `identity-accounts` / `identity.accounts.read` по каталогу, вызывающий проверяет локальную принадлежность. Конкретный потребитель Fit не подтверждён. Регистрация вызывающего по фактической потребности — K1.1/H1–H2. | остаётся · M01/M03 · `TODO` |
| [`elwark.identity.accounts.v1.AccountReadService/GetApplicationMembership`](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/accounts/v1/account_read_service.proto#L14) | [R04][identity]. [fit.draft.membership][fit]. Продукт → Identity.Api, AccountRead | Центральный membership исключён; продукт проверяет локальный доступ. Целевого разрешения нет, основание [§2/§4.1][master]. | удаляется · M01 K1.1 · `REMOVED` |

### elwark.identity.admin.v1.AccountAdminService

Черновой caller — Backoffice.Server → Identity.Api; целевые account/admin данные принадлежат Identity. Для старых операций ControlPanel вызов шёл из браузера в People, коды исходных прав в CP. У очереди, clients, workers и новых контактных метаданных отдельного парного вызова ControlPanel нет. [T09][identity], [BO.TGT.IDENTITY.ADMIN][bo], [CP][cp].

| Идентификатор и объявление | Стороны или прежний источник | Цель, владелец и права | Действие · шаг · статус |
| --- | --- | --- | --- |
| [`elwark.identity.admin.v1.AccountAdminService/BlockAccount`](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/account_admin_service.proto#L16) | [R13][identity]. [CP.ACC.BAN][cp] | Блокировка только входа Identity по действующей матрице `identity.accounts.write` со свежим UV. Продуктовый доступ проверяет продукт. На K1.1 убрать `blocked_until` из запроса и ответа, срок и автоматическое снятие исключены. [Решения владельца][decisions]. | переносится · M01/M05/M07 B3 · `TODO` |
| [`elwark.identity.admin.v1.AccountAdminService/DeleteAccount`](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/account_admin_service.proto#L18) | [R15][identity]. [CP.ACC.DELETE][cp]. [G06][identity] | Чужой аккаунт удаляют `identity.owner` и `identity.admin` со свежим UV, причиной и аудитом Backoffice. Identity атомарно защищает последнего `identity.owner`, применяет локальное удаление и пишет outbox. Продукты применяют событие асинхронно. [Решения владельца][decisions]. | переносится · M01/M05/M07 B3 · `TODO` |
| [`elwark.identity.admin.v1.AccountAdminService/GetAccount`](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/account_admin_service.proto#L14) | [R11][identity]. [CP.ACC.GET][cp]. [FOLIO.HTTP · GET /admin/v1/staff/accounts/{id}][folpar] | Карточка Identity и будущее чтение roles. Каталог `identity.accounts.read`, staff роль и safe выдача K1.1. | переносится · M01/M05/M07 B3 · `TODO` |
| [`elwark.identity.admin.v1.AccountAdminService/ListAccounts`](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/account_admin_service.proto#L13) | [R10][identity]. [CP.ACC.LIST][cp]. [FOLIO.HTTP · GET /admin/v1/staff/accounts][folpar] | Identity безопасно читает общий список. Состав filters открыт. Каталог `identity.accounts.read`, staff роль и safe выдача K1.1. | переносится · M05/M07 B3 · `PARTIAL` |
| [`elwark.identity.admin.v1.AccountAdminService/ListExternalIdentities`](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/account_admin_service.proto#L19) | [R16][identity]. [CP.ACC.CONNECTIONS, CP.ACC.CONFIRM, CP.ACC.CONFUTE][cp] | Безопасные метаданные Google/Microsoft, `identity.accounts.read` по каталогу. Прежнее ручное подтверждение и опровержение владения снимаются. Email — контакт, подтверждается самим пользователем по ссылке. [CP-GAP-CONNECTIONS](../../../Elwark.Backoffice/docs/implementation/controlpanel-parity.md#cp-gap-connections). Безопасная выдача K1.1. | переносится · M05/M07 B3 · `TODO` |
| [`elwark.identity.admin.v1.AccountAdminService/UnblockAccount`](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/account_admin_service.proto#L17) | [R14][identity]. [CP.ACC.UNBAN][cp] | Вход Identity вручную разблокируют `identity.owner` и `identity.admin` со свежим UV. Срок и автоматическое снятие исключены. [Решения владельца][decisions]. | переносится · M01/M05/M07 B3 · `TODO` |
| [`elwark.identity.admin.v1.AccountAdminService/UnlinkExternalIdentity`](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/account_admin_service.proto#L20) | [R17][identity]. [CP.ACC.UNLINK][cp]. [G06][identity] | Backoffice отвязывает Google/Microsoft по допуску `identity.accounts.write` из текущей матрицы `identity.owner`/`identity.admin`, со свежим UV и защитой последнего внешнего входа даже при наличии passkey. Конкретный метод сверяется на K1.1. [CP-GAP-CONNECTIONS](../../../Elwark.Backoffice/docs/implementation/controlpanel-parity.md#cp-gap-connections). | переносится · M01/M05/M07 B3 · `TODO` |
| [`elwark.identity.admin.v1.AccountAdminService/UpdateAccount`](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/account_admin_service.proto#L15) | [R12][identity]. [CP.ACC.PROFILE, CP.ACC.ROLE.ADD, CP.ACC.ROLE.REMOVE][cp]. [G06][identity] | Сотрудник меняет только массив ролей и только при `identity.owner` со свежим UV. Прежний staff profile patch исключён, поддерживаемые личные настройки меняются в своём кабинете Identity. Точная схема ролей — K1.1. [CP-GAP-PROFILE](../../../Elwark.Backoffice/docs/implementation/controlpanel-parity.md#cp-gap-profile). | заменяется · M01/M05/M07 B3 · `TODO` |

### elwark.identity.admin.v1.ContactAdminService

Черновой caller — Backoffice.Server → Identity.Api; целевые account/admin данные принадлежат Identity. Для старых операций ControlPanel вызов шёл из браузера в People, коды исходных прав в CP. У очереди, clients, workers и новых контактных метаданных отдельного парного вызова ControlPanel нет. [T09][identity], [BO.TGT.IDENTITY.ADMIN][bo], [CP][cp].

| Идентификатор и объявление | Стороны или прежний источник | Цель, владелец и права | Действие · шаг · статус |
| --- | --- | --- | --- |
| [`elwark.identity.admin.v1.ContactAdminService/ListContactPoints`](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/contact_admin_service.proto#L11) | [R18][identity] | Только чтение контактных данных уполномоченным сотрудником в Identity-разделе Backoffice. `identity.accounts.read` по каталогу, безопасная выборка K1.1. Пользователь подтверждает свой адрес сам. Прежние подтверждение, опровержение и удаление Email-соединения сотрудником исключены. [CP-GAP-CONNECTIONS](../../../Elwark.Backoffice/docs/implementation/controlpanel-parity.md#cp-gap-connections). | остаётся · M05/M07 B3 · `TODO` |

### elwark.identity.admin.v1.IdentityOperationsService

Черновой caller — Backoffice.Server → Identity.Api; целевые account/admin данные принадлежат Identity. Для старых операций ControlPanel вызов шёл из браузера в People, коды исходных прав в CP. У очереди, clients, workers и новых контактных метаданных отдельного парного вызова ControlPanel нет. [T09][identity], [BO.TGT.IDENTITY.ADMIN][bo], [CP][cp].

| Идентификатор и объявление | Стороны или прежний источник | Цель, владелец и права | Действие · шаг · статус |
| --- | --- | --- | --- |
| [`elwark.identity.admin.v1.IdentityOperationsService/GetClient`](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/operations_service.proto#L16) | [R36][identity]. [J02][identity] | Карточка клиента Identity без credential. Каталог `identity.clients.manage`. UI только читает. | остаётся · M05/M07 B3 · `TODO` |
| [`elwark.identity.admin.v1.IdentityOperationsService/GetMessageQueueOverview`](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/operations_service.proto#L14) | [R34][identity]. [T11, G09][identity] | Безопасные агрегаты текущей очереди для B3. `identity.workers.read` из каталога, поля ответа K1.1. [G09][identity]. | остаётся · M01/K1.1, M05/I7, M07/B3 · `TODO` |
| [`elwark.identity.admin.v1.IdentityOperationsService/ListAuditEvents`](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/operations_service.proto#L12) | [R32][identity]. [BO.TGT.AUDIT][bo] | Backoffice.Server, собственная БД и HTTPS, хранение 90 дней. Журнал и «Activity» видят только управляющие роли своего сервиса. Целевого product RPC и scope нет. [BO.TGT.AUDIT][bo], [Мастер §2.7][audit], [§4.1][master]. `identity.audit.read` снимается. | удаляется · M01 K1.1/M07 B3 · `REMOVED` |
| [`elwark.identity.admin.v1.IdentityOperationsService/ListClients`](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/operations_service.proto#L15) | [R35][identity]. [J02][identity] | Identity client metadata только на чтение; ротация credentials вне UI. Каталог `identity.clients.manage`. UI только читает. | остаётся · M05/M07 B3 · `TODO` |
| [`elwark.identity.admin.v1.IdentityOperationsService/ListWorkers`](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/operations_service.proto#L13) | [R33][identity]. [T11, G09][identity] | Безопасные метаданные работы Worker для B3. `identity.workers.read` из каталога, поля ответа K1.1. [G09][identity]. | остаётся · M01/M05/M07 B3 · `TODO` |

### elwark.identity.admin.v1.MembershipAdminService

Черновой caller — Backoffice.Server → Identity.Api; целевые account/admin данные принадлежат Identity. Для старых операций ControlPanel вызов шёл из браузера в People, коды исходных прав в CP. У очереди, clients, workers и новых контактных метаданных отдельного парного вызова ControlPanel нет. [T09][identity], [BO.TGT.IDENTITY.ADMIN][bo], [CP][cp].

| Идентификатор и объявление | Стороны или прежний источник | Цель, владелец и права | Действие · шаг · статус |
| --- | --- | --- | --- |
| [`elwark.identity.admin.v1.MembershipAdminService/DisableMembership`](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/membership_admin_service.proto#L13) | [R21][identity]. [fit.draft.membership-admin][fit] | Продуктовый запрет остаётся в продукте. Целевого разрешения нет, основание [§2/§4.1][master]. | удаляется · M01 K1.1 · `REMOVED` |
| [`elwark.identity.admin.v1.MembershipAdminService/EnsureMembership`](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/membership_admin_service.proto#L12) | [R20][identity]. [fit.draft.membership-admin][fit] | Локальный аккаунт создаётся в продукте. Целевого разрешения нет, основание [§2/§4.1][master]. | удаляется · M01 K1.1 · `REMOVED` |
| [`elwark.identity.admin.v1.MembershipAdminService/ListMemberships`](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/membership_admin_service.proto#L11) | [R19][identity]. [fit.draft.membership-admin][fit] | Список центрального membership исключён. Целевого разрешения нет, основание [§2/§4.1][master]. | удаляется · M01 K1.1 · `REMOVED` |

### elwark.identity.admin.v1.MessageAdminService

Черновой caller — Backoffice.Server → Identity.Api; целевые account/admin данные принадлежат Identity. Для старых операций ControlPanel вызов шёл из браузера в People, коды исходных прав в CP. У очереди, clients, workers и новых контактных метаданных отдельного парного вызова ControlPanel нет. [T09][identity], [BO.TGT.IDENTITY.ADMIN][bo], [CP][cp].

| Идентификатор и объявление | Стороны или прежний источник | Цель, владелец и права | Действие · шаг · статус |
| --- | --- | --- | --- |
| [`elwark.identity.admin.v1.MessageAdminService/CancelMessageRequest`](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/message_admin_service.proto#L14) | [R30][identity] | Ручная отмена сообщения исключена. Целевого разрешения нет, основание [§2/§4.1][master]. | удаляется · M01 K1.1 · `REMOVED` |
| [`elwark.identity.admin.v1.MessageAdminService/GetMessageRequest`](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/message_admin_service.proto#L12) | [R28][identity]. [G09][identity] | Чтение безопасных метаданных очереди в B3. После очистки строки её статус и история недоступны. `identity.messages.read` по каталогу, поля ответа и представление состояния K1.1. | остаётся · M01/K1.1, M05/I7, M07/B3 · `TODO` |
| [`elwark.identity.admin.v1.MessageAdminService/ListMessageRequests`](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/message_admin_service.proto#L11) | [R27][identity]. [G09][identity] | Чтение безопасных метаданных текущей очереди в B3 без тел, адресов и секретов. `identity.messages.read` по каталогу, поля ответа K1.1. Отмена, ручной повтор и reconciliation исключены. | остаётся · M01/K1.1, M05/I7, M07/B3 · `TODO` |
| [`elwark.identity.admin.v1.MessageAdminService/RequestMessageReconciliation`](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/message_admin_service.proto#L15) | [R31][identity] | Reconciliation исключён по §2.5. Целевого разрешения нет, основание [§2/§4.1][master]. | удаляется · M01 K1.1 · `REMOVED` |
| [`elwark.identity.admin.v1.MessageAdminService/RetryMessageRequest`](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/message_admin_service.proto#L13) | [R29][identity] | Ручной повтор запрещён; минутный retry выполняет Worker. Целевого разрешения нет, основание [§2/§4.1][master]. | удаляется · M01 K1.1 · `REMOVED` |

### elwark.identity.admin.v1.SessionAdminService

Черновой caller — Backoffice.Server → Identity.Api; целевые account/admin данные принадлежат Identity. Для старых операций ControlPanel вызов шёл из браузера в People, коды исходных прав в CP. У очереди, clients, workers и новых контактных метаданных отдельного парного вызова ControlPanel нет. [T09][identity], [BO.TGT.IDENTITY.ADMIN][bo], [CP][cp].

| Идентификатор и объявление | Стороны или прежний источник | Цель, владелец и права | Действие · шаг · статус |
| --- | --- | --- | --- |
| [`elwark.identity.admin.v1.SessionAdminService/ListPasskeys`](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/session_admin_service.proto#L14) | [R25][identity]. [FOLIO.HTTP · GET /admin/v1/staff/accounts/{id}][folpar] | Безопасные метаданные Identity без credential proof. Каталог `identity.accounts.read`, staff роль и safe выдача K1.1. | остаётся · M05/M07 B3 · `TODO` |
| [`elwark.identity.admin.v1.SessionAdminService/ListSessions`](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/session_admin_service.proto#L11) | [R22][identity]. [FOLIO.HTTP · GET /admin/v1/staff/sessions][folpar] | Список сеансов исключён. Целевого разрешения нет, основание [§2/§4.1][master]. | удаляется · M01 K1.1 · `REMOVED` |
| [`elwark.identity.admin.v1.SessionAdminService/RevokeAccountSessions`](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/session_admin_service.proto#L13) | [R24][identity]. [FOLIO.HTTP · DELETE /admin/v1/staff/accounts/{id}/sessions][folpar] | Общий отзыв сессий по `identity.sessions.revoke` со свежим UV, доступный `identity.owner` и `identity.admin`. Своя команда «Выйти везде» — отдельный HTTPS-сценарий. Это разрешение само по себе не даёт отзыва чужого passkey. [Решения владельца][decisions]. | остаётся · M03/M05/M07 B3 · `TODO` |
| [`elwark.identity.admin.v1.SessionAdminService/RevokePasskey`](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/session_admin_service.proto#L15) | [R26][identity]. [FOLIO.HTTP · DELETE /admin/v1/staff/accounts/{id}/passkeys/{key}][folpar]. [G06][identity] | Чужой passkey отзывает только `identity.owner` со свежим UV. Identity проверяет роль для этой операции отдельно от общего отзыва сеансов. Регистрация чужого ключа и административный обход восстановления исключены. [Решения владельца][decisions]. Допуск и форму проверки закрепляет K1.1. | остаётся · M01/M05/M07 B3 · `TODO` |
| [`elwark.identity.admin.v1.SessionAdminService/RevokeSession`](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/session_admin_service.proto#L12) | [R23][identity]. [FOLIO.HTTP · DELETE /admin/v1/staff/accounts/{id}/sessions/{session}][folpar] | Выборочный отзыв исключён. Целевого разрешения нет, основание [§2/§4.1][master]. | удаляется · M01 K1.1 · `REMOVED` |

### elwark.identity.admin.v1.StaffAdminService

Черновой caller — Backoffice.Server → Identity.Api; целевые account/admin данные принадлежат Identity. Для старых операций ControlPanel вызов шёл из браузера в People, коды исходных прав в CP. У очереди, clients, workers и новых контактных метаданных отдельного парного вызова ControlPanel нет. [T09][identity], [BO.TGT.IDENTITY.ADMIN][bo], [CP][cp].

| Идентификатор и объявление | Стороны или прежний источник | Цель, владелец и права | Действие · шаг · статус |
| --- | --- | --- | --- |
| [`elwark.identity.admin.v1.StaffAdminService/GetEffectivePermissions`](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/staff_admin_service.proto#L14) | [R40][identity]. [T08][identity] | Чужие grants исключены; текущий staff context и локальные product permissions. Целевого разрешения нет, основание [§2/§4.1][master]. | удаляется · M01 K1.1 · `REMOVED` |
| [`elwark.identity.admin.v1.StaffAdminService/GrantRole`](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/staff_admin_service.proto#L12) | [R38][identity]. [CP.ACC.ROLE.ADD][cp] | Staff grant ID исключён; меняется массив roles. Целевого разрешения нет, основание [§2/§4.1][master]. | удаляется · M01 K1.1 · `REMOVED` |
| [`elwark.identity.admin.v1.StaffAdminService/ListGrants`](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/staff_admin_service.proto#L11) | [R37][identity]. [CP.ACC.GET][cp] | Отдельный grant read исключён; роли читает AccountAdmin. Целевого разрешения нет, основание [§2/§4.1][master]. | удаляется · M01 K1.1 · `REMOVED` |
| [`elwark.identity.admin.v1.StaffAdminService/RevokeGrant`](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/admin/v1/staff_admin_service.proto#L13) | [R39][identity]. [CP.ACC.ROLE.REMOVE][cp] | Отзыв отдельного grant исключён; меняется массив roles. Целевого разрешения нет, основание [§2/§4.1][master]. | удаляется · M01 K1.1 · `REMOVED` |

### elwark.identity.events.v1.AccountEventsReceiverService


| Идентификатор и объявление | Стороны или прежний источник | Цель, владелец и права | Действие · шаг · статус |
| --- | --- | --- | --- |
| [`elwark.identity.events.v1.AccountEventsReceiverService/DeliverAccountEvent`](https://github.com/nmakhmutov/Elwark.Contracts/blob/v1.0.1/proto/elwark/identity/events/v1/account_events_receiver_service.proto#L11) | [R08][identity]. [elwark.identity.account.deleted.v1][fol]. [fit.identity.account.deleted, fit.draft.events-other, fit.draft.staff-grant-changed][fit]. [E01, E02, E03, E05, T07, G05][identity]. Производитель Identity.Api, доставляет Identity.Worker → подписчики | Identity.Worker доставляет `AccountDeleted` в Folio, Fit и Billing после L0. ACK означает durable receive/apply. Для создания, обновления профиля и блокировки обработчик доставки Identity определён, обязательные продуктовые подписчики не подтверждены. Backoffice не подписывается. Схема и per-receiver scopes — K1.1/I6. [G05][identity], [BILL-12][billing]. | остаётся · M01/M05/M08/M09/M09B · `TODO` |

### elwark.identity.messaging.v1.MessagingService


| Идентификатор и объявление | Стороны или прежний источник | Цель, владелец и права | Действие · шаг · статус |
| --- | --- | --- | --- |
| [`elwark.identity.messaging.v1.MessagingService/CancelMessage`](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/messaging/v1/messaging_service.proto#L78) | [R07][identity]. [fit.draft.message.cancel][fit]. Продукт → Identity.Api, очередь | Отмена сообщения и её разрешение исключены. Целевого разрешения нет, основание [§2/§4.1][master]. | удаляется · M01 K1.1 · `REMOVED` |
| [`elwark.identity.messaging.v1.MessagingService/EnqueueMessage`](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/messaging/v1/messaging_service.proto#L76) | [R05][identity]. [FOLIO.TARGET.MESSAGING, FOLIO.MAIL.GIFT][fol]. [fit.identity.message.enqueue][fit]. [T05][identity]. Продукт → Identity.Api, очередь | Folio/Fit рендерят готовый content; Identity владеет очередью и доставкой. Machine token своего caller. Точный scope и audience — K1.1. | заменяется · M01/M04/M08 F2/M09 H2 · `TODO` |
| [`elwark.identity.messaging.v1.MessagingService/GetMessageStatus`](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/messaging/v1/messaging_service.proto#L77) | [R06][identity]. [FOLIO.TARGET.MESSAGING][fol]. [fit.identity.message.status][fit]. [T05, G11][identity]. Продукт → Identity.Api, очередь | `pending`/`sent`/`not_found` доступны только своему вызывающему. Конкретный потребитель Fit не подтверждён. Форма статуса, scope и аудитория — K1.1. | заменяется · M01/M04/M08 · `TODO` |

### elwark.identity.security.v1.StaffAuthorizationService


| Идентификатор и объявление | Стороны или прежний источник | Цель, владелец и права | Действие · шаг · статус |
| --- | --- | --- | --- |
| [`elwark.identity.security.v1.StaffAuthorizationService/AuthorizeOperation`](https://github.com/nmakhmutov/Elwark.Contracts/blob/099493bba56a23b7ec209eea0bf7880a11dbbd1b/proto/elwark/identity/security/v1/staff_authorization_service.proto#L11) | [R09][identity]. [BO.TGT.IDENTITY.ADMISSION][bo]. [T08][identity]. Backoffice.Server или доверенный backend → Identity.Api | Identity admission/session/UV, business permissions принадлежат продукту. Судьба draft-полей открыта. Новое чтение контекста — отдельная строка. Draft `identity-staff` / `identity.staff.authorize`. Доверенный caller, fail closed, fresh UV при опасном действии. | заменяется · M01/M05/M07 · `PARTIAL` |

## Объявленные цели вне текущих RPC

Назначение и доступ приведены для целевых операций. Точные сигнатуры, scopes и аудитории закрепляются в K1.1/K1.4.
[§2.2/§4.1 мастера][master], [K1.4](../MIGRATION.md#k14-proto-billing).

| Цель | Вызывающий → принимающий / владелец | Исходное действие и допуск | Действие · шаг · статус |
| --- | --- | --- | --- |
| `StaffAuthorizationService.GetAccessContext` | Backoffice.Server → Identity.Api, Identity владеет admission/session/UV | T08 и BO.TGT.IDENTITY.ADMISSION. Отдельный проект scope `identity.staff.context` по дополнениям Contracts. Проверяется контекст текущего оператора. [T08][identity], [дополнения Contracts](../USER-DATA-CONTRACT-GAPS.md), [B2][bo-plan] | заменяется локальный Folio staff admission · M01/M05/M07 · `TODO` |
| AccountAdmin, чтение/замена `accounts.roles` | Backoffice.Server → Identity.Api | CP.ACC.ROLE.ADD/REMOVE и старые Folio staff роли. Меняет только `identity.owner` со свежим UV. Точное имя RPC и read scope K1.1. [CP][cp], [§2.3/§4.1][master] | заменяется grant CRUD · M01/M05/M07 · `TODO` |
| `ListOffers`, `CreateCheckout`, `GetCheckout` | Folio → Billing, Billing владеет checkout и офферами | FOLIO.TARGET.BILLING.CHECKOUT. Machine token, ownership покупателя, точные права K1.4. [Folio][fol], [S9](../../../Elwark.Folio/docs/tasks/07-server-refactoring.md#s9-подключение-к-elwarkbilling) | переносится из Folio · M01/K1.4 до L1, M09B/S9 (L4) · `PARTIAL` |
| `ListOffers`, `CreateCheckout`, `GetCheckout` | Fit → Billing при утверждении платных тарифов. Billing владеет предложениями и checkout | `fit.billing.offers`, `fit.billing.checkout.create`, `fit.billing.checkout.get`. Права и привязка ждут решения владельца Fit/Billing. [Отложенный Billing](../../../Elwark.Fit/docs/implementation/consumer-inventory.md#отложенный-billing) | переносится в будущую работу после L7 при отдельном решении о платных тарифах · `TODO` |
| `ListReceipts`, `GetReceipt` | Identity.Api → Billing, Billing владеет чеками | T03/G08, новый раздел «Покупки». AccountId из своей сессии, машинная авторизация и проверка принадлежности каждого чека, отказ при чужом ID или отсутствии machine identity. Схема, аудитория и scopes — K1.4, источник чека — L0. [BILL-05/06][billing], [Identity][identity], [Folio][fol] | переносится чтение финансовой информации · M01/M09B L5 · `PARTIAL` |
| `HandleBillingEvent`, `PurchaseCompleted` и `PurchaseReversed` | Производитель Billing → подписчик Folio | Folio сейчас принимает provider webhook. Целевой caller Billing, scope и типы K1.4. Folio обеспечивает идемпотентность применения. [Folio][fol], [S9](../../../Elwark.Folio/docs/tasks/07-server-refactoring.md#s9-подключение-к-elwarkbilling) | заменяется внешний webhook в Folio · M01/K1.4 до L1, M09B/S9 (L4) · `PARTIAL` |
| `HandleBillingEvent`, `PurchaseCompleted` и `PurchaseReversed` | Производитель Billing → условный подписчик Fit | `fit.billing.purchase.completed`, `fit.billing.purchase.reversed`. Billing владеет событиями покупки, Fit будет владеть применением к своему доступу. Machine audience и scopes ждут решения владельца Fit/Billing. [Отложенный Billing](../../../Elwark.Fit/docs/implementation/consumer-inventory.md#отложенный-billing) | переносится в будущую работу после L7 при отдельном решении о платных тарифах · `TODO` |
| Billing `OperationsService` | Backoffice.Server → Billing | BO.TGT.BILLING. Предложения и цены, заказы, нормализованные события платежей, состояние и маршрутизация провайдеров, разрешённые записи и ручной возврат. `billing.viewer` и `billing.admin` читают, `billing.admin` пишет. Fake включается конфигурацией. Точные поля, методы и эквивалентность прежних проверок — K1.4/L6/B6a. [BILL-07–10][billing], [B0][folpar], [Backoffice][bo] | переносится из Folio · M01 K1.4 до L1/M09B L6 · `PARTIAL` |
| `elwark.identity.account.deleted.v1` для Billing | Производитель Identity, доставляет Identity.Worker → Billing | Целевая подписка Billing после решения L0 о хранении финансовых данных. До решения Billing событие не обрабатывает и ничего не стирает. Адаптер, scope и проверка — K1.1/I6 и M09B. [BILL-12][billing], [T07/G05][identity], [§2.8][master] | остаётся целевой подпиской · M05/M09B L0 · `PARTIAL` |

Локальные [инвентарь Billing][billing] и [O0 Billing][billing-o0] описывают старый SPA и целевой граф.
В срезе нет целевого сервиса Billing и его proto. K1.4 готовит четыре proto до L1. L0 на M09B решает вопросы
провайдера, чеков и хранения финансовых записей. Участие Fit остаётся условным после L7.

## Folio. Уведомление об изменении лицензии

Исходный маршрут `POST /admin/v1/licenses/gifts` создаёт подарок от staff, получает email, записывает
`admin_license_gifts` и вызывает `Recovery::queue_key` для новой выдачи в той же транзакции. Worker
отправляет письмо с ключом при доступном провайдере. [Выдача в сервере][gift],
[FOLIO.ISSUE.GIFT, FOLIO.MAIL.GIFT, FOLIO.MAIL.RECOVERY][fol], [REST parity][folpar].

Сейчас CLI принимает `issue MAJOR EMAIL` ([команда](../../../Elwark.Folio/server-rust/src/command.rs#L68)). После задачи 5 S2 (после S4) и до M08 CLI выдаёт подарок только на существующий локальный AccountId. На M08 Backoffice.Server проверяет сотрудника
и вызывает Folio `IssueGift` для зарегистрированного AccountId. Folio подтверждает его через Identity
AccountRead и идемпотентно создаёт локальный аккаунт при отсутствии. Folio F2 сохраняет изменение лицензии
и запись source outbox вместе. Folio готовит subject/text/optional html до `EnqueueMessage`. Для подарка
содержание сообщает о выдаче и способе войти. Требуются AccountId, устойчивый `idempotency_key` и абсолютный
UTC `scheduled_at`. Связь со своим ресурсом и результатом передачи остаётся у Folio. Секреты, ключи лицензий,
адрес, provider payload и business oneof в целевую передачу не входят. Содержимое других grant-change
сценариев и точные wire поля остаются F2/K1.1. [F2–F3][folio-plan], [каталог Identity §4][policy], [мастер §2.5][master].

Identity принимает первый запрос для trusted caller/key, сам определяет verified contact, канал и отправителя.
Identity.Worker отправляет из своей очереди. Неудачи 1–4 откладывают попытку на минуту, пятая даёт
безопасный лог и удаление. После provider acceptance ближайший cleanup удаляет запись. Возможен дубль после
потери ACK/перезапуска. Вызов `GetMessageStatus` показывает только свой `pending`/`sent`/`not_found`.
`CheckDelivery`, отмены, ручной retry, pending TTL и отдельный секретный ключ в письме исключены на M01/K1.1.
[Мастер §2.5/§4.1][master], [F2][folio-plan], [семантика](rpc-semantics.md#пробелы-k11).

## Границы цели

- Обычный вход и регистрация в Identity — Google/Microsoft. Passkey служит дополнительной защитой.
  Восстановление требует доказательства привязанного провайдера и настроенного TOTP (6 цифр, 30 секунд,
  допуск ±1 шаг) либо одноразового recovery code. До нового passkey действует recovery-only session.
  Контактное подтверждение и доставка принадлежат Identity. [§2.3/§2.5][master].
- Продукт владеет своим локальным аккаунтом и баном, Fit — Google Health consent, токенами и данными.
  Folio/Fit не делают прямых вызовов друг друга. AccountId — положительный bigint, на wire decimal string.
  [§2.1–2.3/§2.9][master].
- Межсервисные операции используют приватный native gRPC по HTTP/2 и машинные токены с разделением аудиторий.
  Нормативный транспорт gRPC/TLS, уточнение TLS или h2c на приватной сети Railway отнесено к O1.
  Browser ↔ собственный BFF, OIDC, вебхуки и внешний desktop licensing Folio остаются HTTPS. [§2.1/§2.2][master].
- Identity атомарно публикует AccountDeleted в outbox, фиксированные подписчики применяют его через inbox
  и отвечают durable ACK. Удаление outbox/deliveries — после всех ACK, постоянный retry раз в минуту.
  Backoffice проверяет допуск на каждом запросе и не является подписчиком. Identity не опрашивает
  продуктовый статус. Folio удаляет все лицензии, включая оплаченные, и ключи/активации. Fit очищает
  health-данные и токены. Billing становится подписчиком после решения L0 о хранении финансовых записей. [§2.6/§2.8/§2.9][master].
- Список сеансов, выборочный отзыв, централизованный membership и product grants, product admin audit,
  архив персональных данных, product backup RPC исключены. Backoffice хранит журнал 90 дней. Управляющие роли читают записи только своих сервисов, согласно [§2.7][audit].
  People/Notification/Kafka и старый ControlPanel выводятся на M11–M12. [§2.3/§2.7/§2.8/§4.1][master].

## Канонические источники действий

Идентификаторы ниже ссылаются на исходные строки целиком, включая HTTP-метод, обработчик,
текущего владельца, право и цель. Указатель связывает весь набор строк со срезом Contracts.
Таблицы B0, Identity, Folio и Fit остаются источниками решения в своей области.

| Источник | ID или группа ID | Точка сверки и судьба |
| --- | --- | --- |
| [Folio][fol] | `FOLIO.ISSUE.GIFT`, `FOLIO.MAIL.GIFT`, `FOLIO.TARGET.ADMIN`, `FOLIO.TARGET.ACCOUNTREAD`, `FOLIO.TARGET.MESSAGING`, `elwark.identity.account.deleted.v1` | Прямая строка RPC выше, с областью допуска, шагом и статусом. |
| [Folio parity][folpar] | `FOLIO.HTTP · GET /admin/v1/overview`, `FOLIO.HTTP · GET /admin/v1/licenses`, `FOLIO.HTTP · GET /admin/v1/licenses/{id}`, `FOLIO.HTTP · PATCH /admin/v1/licenses/{id}`, `FOLIO.HTTP · POST /admin/v1/licenses/gifts`, `FOLIO.HTTP · GET /admin/v1/accounts`, `FOLIO.HTTP · GET /admin/v1/accounts/{id}`, `FOLIO.HTTP · PATCH /admin/v1/accounts/{id}`, `FOLIO.HTTP · GET /admin/v1/accounts/{id}/licenses`, `FOLIO.HTTP · GET /admin/v1/feature-flags` | Прямая строка RPC выше, с областью допуска, шагом и статусом. |
| [Folio parity][folpar] | `FOLIO.HTTP · GET /admin/v1/feature-flags/{id}`, `FOLIO.HTTP · POST /admin/v1/feature-flags`, `FOLIO.HTTP · PATCH /admin/v1/feature-flags/{id}`, `FOLIO.HTTP · DELETE /admin/v1/feature-flags/{id}`, `FOLIO.HTTP · GET /admin/v1/license-groups`, `FOLIO.HTTP · GET /admin/v1/license-groups/{id}`, `FOLIO.HTTP · POST /admin/v1/license-groups`, `FOLIO.HTTP · PATCH /admin/v1/license-groups/{id}`, `FOLIO.HTTP · DELETE /admin/v1/license-groups/{id}`, `FOLIO.HTTP · PUT /admin/v1/licenses/{id}/group` | Прямая строка RPC выше, с областью допуска, шагом и статусом. |
| [Folio parity][folpar] | `FOLIO.HTTP · GET /admin/v1/licenses/{id}/feature-overrides`, `FOLIO.HTTP · PUT /admin/v1/licenses/{id}/feature-overrides/{flag}`, `FOLIO.HTTP · DELETE /admin/v1/licenses/{id}/feature-overrides/{flag}`, `FOLIO.HTTP · GET /admin/v1/licenses/{id}/features`, `FOLIO.HTTP · GET /admin/v1/licenses/{id}/device-activations`, `FOLIO.HTTP · GET /admin/v1/licenses/{id}/validation-events`, `FOLIO.HTTP · GET /admin/v1/orders`, `FOLIO.HTTP · GET /admin/v1/orders/{id}`, `FOLIO.HTTP · GET /admin/v1/payments/events`, `FOLIO.HTTP · GET /admin/v1/payments/providers` | Прямая строка RPC выше, с областью допуска, шагом и статусом. |
| [Folio parity][folpar] | `FOLIO.HTTP · GET /admin/v1/payments/routing-rules`, `FOLIO.HTTP · GET /admin/v1/products`, `FOLIO.HTTP · GET /admin/v1/products/{id}`, `FOLIO.HTTP · PATCH /admin/v1/products/{id}`, `FOLIO.HTTP · POST /admin/v1/products/{id}/prices`, `FOLIO.HTTP · GET /admin/v1/prices`, `FOLIO.HTTP · GET /admin/v1/prices/{id}`, `FOLIO.HTTP · PATCH /admin/v1/prices/{id}`, `FOLIO.HTTP · DELETE /admin/v1/prices/{id}`, `FOLIO.HTTP · GET /admin/v1/releases` | Прямая строка RPC выше, с областью допуска, шагом и статусом. |
| [Folio parity][folpar] | `FOLIO.HTTP · GET /admin/v1/releases/{id}`, `FOLIO.HTTP · GET /admin/v1/releases/artifacts`, `FOLIO.HTTP · GET /admin/v1/releases/storage-cleanup`, `FOLIO.HTTP · GET /admin/v1/desktop-api/registrations`, `FOLIO.HTTP · GET /admin/v1/staff/accounts`, `FOLIO.HTTP · GET /admin/v1/staff/accounts/{id}`, `FOLIO.HTTP · DELETE /admin/v1/staff/accounts/{id}/passkeys/{key}`, `FOLIO.HTTP · DELETE /admin/v1/staff/accounts/{id}/sessions/{session}`, `FOLIO.HTTP · DELETE /admin/v1/staff/accounts/{id}/sessions`, `FOLIO.HTTP · GET /admin/v1/staff/sessions` | Прямая строка RPC выше, с областью допуска, шагом и статусом. |
| [Folio parity][folpar] | `FOLIO.HTTP · GET /admin/v1/audit-events` | Прямая строка RPC выше, с областью допуска, шагом и статусом. |
| [ControlPanel parity][cp] | `CP.ACC.LIST`, `CP.ACC.GET`, `CP.ACC.PROFILE`, `CP.ACC.CONNECTIONS`, `CP.ACC.CONFIRM`, `CP.ACC.CONFUTE`, `CP.ACC.UNLINK`, `CP.ACC.ROLE.ADD`, `CP.ACC.ROLE.REMOVE`, `CP.ACC.BAN` | Прямая строка RPC выше, с областью допуска, шагом и статусом. |
| [ControlPanel parity][cp] | `CP.ACC.UNBAN`, `CP.ACC.DELETE` | Прямая строка RPC выше, с областью допуска, шагом и статусом. |
| [Backoffice][bo] | `BO.TGT.IDENTITY.ADMISSION`, `BO.TGT.IDENTITY.ADMIN`, `BO.TGT.FOLIO`, `BO.TGT.FIT`, `BO.TGT.AUDIT` | Прямая строка RPC выше, с областью допуска, шагом и статусом. |
| [Identity][identity] | `P01`, `P02`, `J02`, `E01`, `E02`, `E03`, `E05`, `T04`, `T05`, `T07` | Прямая строка RPC выше, с областью допуска, шагом и статусом. |
| [Identity][identity] | `T08`, `T09`, `T11`, `R01`, `R02`, `R03`, `R04`, `R05`, `R06`, `R07` | Прямая строка RPC выше, с областью допуска, шагом и статусом. |
| [Identity][identity] | `R08`, `R09`, `R10`, `R11`, `R12`, `R13`, `R14`, `R15`, `R16`, `R17` | Прямая строка RPC выше, с областью допуска, шагом и статусом. |
| [Identity][identity] | `R18`, `R19`, `R20`, `R21`, `R22`, `R23`, `R24`, `R25`, `R26`, `R27` | Прямая строка RPC выше, с областью допуска, шагом и статусом. |
| [Identity][identity] | `R28`, `R29`, `R30`, `R31`, `R32`, `R33`, `R34`, `R35`, `R36`, `R37` | Прямая строка RPC выше, с областью допуска, шагом и статусом. |
| [Identity][identity] | `R38`, `R39`, `R40`, `G05`, `G06`, `G09`, `G11` | Прямая строка RPC выше, с областью допуска, шагом и статусом. |
| [Fit][fit] | `fit.identity.account-read`, `fit.identity.message.enqueue`, `fit.identity.message.status`, `fit.identity.account.deleted`, `fit.operations.connections.list`, `fit.operations.connections.get`, `fit.operations.jobs.list`, `fit.operations.jobs.get`, `fit.operations.jobs.retry`, `fit.operations.providers.list` | Прямая строка RPC выше, с областью допуска, шагом и статусом. |
| [Fit][fit] | `fit.operations.providers.get`, `fit.draft.membership`, `fit.draft.membership-admin`, `fit.draft.account-read-extra`, `fit.draft.check-delivery`, `fit.draft.message.cancel`, `fit.draft.staff-grant-changed`, `fit.draft.events-other`, `fit.draft.operations.audit` | Прямая строка RPC выше, с областью допуска, шагом и статусом. |
| [Folio parity][folpar] | `FOLIO.HTTP · PATCH /admin/v1/staff/accounts/{id}`, `FOLIO.HTTP · DELETE /admin/v1/staff/accounts/{id}`, `FOLIO.HTTP · GET /admin/v1/staff/invitations`, `FOLIO.HTTP · POST /admin/v1/staff/invitations`, `FOLIO.HTTP · DELETE /admin/v1/staff/invitations/{id}`, `FOLIO.HTTP · POST /admin/v1/staff/invitations/{id}/resends` | Legacy Folio staff снимается с REST на S4/M06. Роли и допуск Identity/Backoffice M05/M07. Email PATCH отображается в UI, сервер отклоняет его. Приглашения и выборочные сеансы не переносятся. [§2.3/§2.9][master]. |
| [Folio parity][folpar] | `FOLIO.HTTP · GET /admin/v1/auth/session`, `FOLIO.HTTP · DELETE /admin/v1/auth/session`, `FOLIO.HTTP · POST /admin/v1/auth/ceremonies/session/start`, `FOLIO.HTTP · POST /admin/v1/auth/ceremonies/session/finish`, `FOLIO.HTTP · POST /admin/v1/auth/ceremonies/activation/start`, `FOLIO.HTTP · POST /admin/v1/auth/ceremonies/activation/finish`, `FOLIO.HTTP · POST /admin/v1/auth/ceremonies/confirmation/start`, `FOLIO.HTTP · POST /admin/v1/auth/ceremonies/confirmation/finish`, `FOLIO.HTTP · POST /admin/v1/auth/ceremonies/passkey/start`, `FOLIO.HTTP · POST /admin/v1/auth/ceremonies/passkey/finish` | Браузерный допуск, OIDC/UV и BFF. Старые REST вызовы уходят M06/S4. Цель BO.TGT.BROWSER/ADMISSION M07, gRPC только между backend. [§2.3/§2.9][master]. |
| [Folio parity][folpar] | `FOLIO.HTTP · GET /admin/v1/auth/google/start`, `FOLIO.HTTP · GET /admin/v1/auth/google/callback`, `FOLIO.HTTP · GET /admin/v1/auth/google/status` | Браузерный допуск, OIDC/UV и BFF. Старые REST вызовы уходят M06/S4. Цель BO.TGT.BROWSER/ADMISSION M07, gRPC только между backend. [§2.3/§2.9][master]. |
| [Folio parity][folpar] | `FOLIO.HTTP · GET /admin/v1/license-recovery/requests`, `FOLIO.HTTP · GET /admin/v1/license-recovery/deliveries` | Локальное email-восстановление исключено на S2, старый REST снимается S4. Целевого RPC нет. [Задача 07][folio07]. |
| [Folio parity][folpar] | `FOLIO.RES · licenses`, `FOLIO.RES · license-groups`, `FOLIO.RES · orders`, `FOLIO.RES · payment-events`, `FOLIO.RES · payment-providers`, `FOLIO.RES · payment-routes`, `FOLIO.RES · products`, `FOLIO.RES · feature-flags`, `FOLIO.RES · prices`, `FOLIO.RES · releases` | Ресурс и действие проверяются через связанные HTTP или BFF строки B0. Самостоятельный RPC для UI-компонента неприменим. Принятые цели и исключения приведены в F-GAP. |
| [Folio parity][folpar] | `FOLIO.RES · release-assets`, `FOLIO.RES · release-deletions`, `FOLIO.RES · recovery-tokens`, `FOLIO.RES · recovery-deliveries`, `FOLIO.RES · desktop-api-keys`, `FOLIO.RES · accounts`, `FOLIO.RES · admin-accounts`, `FOLIO.RES · admin-invitations`, `FOLIO.RES · admin-sessions`, `FOLIO.RES · admin-audit` | Ресурс и действие проверяются через связанные HTTP или BFF строки B0. Самостоятельный RPC для UI-компонента неприменим. Принятые цели и исключения приведены в F-GAP. |
| [Folio parity][folpar] | `FOLIO.UI.NAV`, `FOLIO.UI.OVERVIEW`, `FOLIO.UI.ACTIVITY`, `FOLIO.UI.SETTINGS`, `FOLIO.UI.ACCOUNT`, `FOLIO.UI.LIST`, `FOLIO.UI.DETAIL`, `FOLIO.UI.LICENSES`, `FOLIO.UI.FLAGS`, `FOLIO.UI.CATALOG` | Ресурс и действие проверяются через связанные HTTP или BFF строки B0. Самостоятельный RPC для UI-компонента неприменим. Принятые цели и исключения приведены в F-GAP. |
| [Folio parity][folpar] | `FOLIO.UI.ORDERS`, `FOLIO.UI.ALL-ACCOUNTS`, `FOLIO.UI.STAFF`, `FOLIO.UI.AUTH`, `FOLIO.UI.TRANSPORT` | Ресурс и действие проверяются через связанные HTTP или BFF строки B0. Самостоятельный RPC для UI-компонента неприменим. Принятые цели и исключения приведены в F-GAP. |
| [ControlPanel parity][cp] | `CP.CTRY.LIST`, `CP.CTRY.GET`, `CP.CTRY.CREATE`, `CP.CTRY.UPDATE`, `CP.CTRY.DELETE`, `CP.EDU.TOPICS.LIST`, `CP.EDU.TOPICS.SEARCH`, `CP.EDU.TOPICS.GET`, `CP.EDU.TOPICS.PUBLISH`, `CP.EDU.TOPICS.CREATE` | Исключено владельцем из Backoffice. Удаление старого ControlPanel на M12. Целевой RPC и право неприменимы. [§2.9][master]. |
| [ControlPanel parity][cp] | `CP.EDU.TOPICS.UPDATE`, `CP.EDU.TOPICS.TAG.ADD`, `CP.EDU.TOPICS.TAG.REMOVE`, `CP.EDU.TOPICS.RELATION.ADD`, `CP.EDU.TOPICS.RELATION.REMOVE`, `CP.EDU.EVENTS.GET`, `CP.EDU.EVENTS.QUESTION.ADD`, `CP.EDU.EVENTS.QUESTION.UPDATE`, `CP.EDU.EVENTS.QUESTION.DELETE`, `CP.EDU.EVENT.RULES.LIST` | Исключено владельцем из Backoffice. Удаление старого ControlPanel на M12. Целевой RPC и право неприменимы. [§2.9][master]. |
| [ControlPanel parity][cp] | `CP.EDU.EVENT.RULES.CREATE`, `CP.EDU.EVENT.RULES.UPDATE`, `CP.EDU.EVENT.RULES.DELETE`, `CP.EDU.TEST.GET`, `CP.EDU.TEST.QUESTION.DELETE`, `CP.EDU.TEST.RULES.LIST`, `CP.EDU.TEST.RULES.CREATE`, `CP.EDU.TEST.RULES.UPDATE`, `CP.EDU.TEST.RULES.DELETE` | Исключено владельцем из Backoffice. Удаление старого ControlPanel на M12. Целевой RPC и право неприменимы. [§2.9][master]. |
| [Identity][identity] | `P03`, `P04`, `P05`, `P06`, `P07`, `P08`, `P09`, `P10`, `P11`, `P12` | Legacy People вызовы, браузерный HTTPS и регистрации OIDC. Новые shared RPC только в прямой карте. Исключения и неизвестные legacy callers — G01–G03/G10. [§2.3/§4][master]. |
| [Identity][identity] | `H01`, `H02`, `H03`, `H04`, `H05`, `H06`, `H07`, `H08`, `H09`, `H10` | Legacy People вызовы, браузерный HTTPS и регистрации OIDC. Новые shared RPC только в прямой карте. Исключения и неизвестные legacy callers — G01–G03/G10. [§2.3/§4][master]. |
| [Identity][identity] | `H11`, `H12`, `H13`, `H14`, `H15`, `H16`, `C01`, `C02`, `C03`, `C04` | Legacy People вызовы, браузерный HTTPS и регистрации OIDC. Новые shared RPC только в прямой карте. Исключения и неизвестные legacy callers — G01–G03/G10. [§2.3/§4][master]. |
| [Identity][identity] | `C05`, `C06`, `C07`, `C08`, `C09`, `S01`, `S02`, `S03`, `S04`, `S05` | Legacy People вызовы, браузерный HTTPS и регистрации OIDC. Новые shared RPC только в прямой карте. Исключения и неизвестные legacy callers — G01–G03/G10. [§2.3/§4][master]. |
| [Identity][identity] | `S06` | Legacy People вызовы, браузерный HTTPS и регистрации OIDC. Новые shared RPC только в прямой карте. Исключения и неизвестные legacy callers — G01–G03/G10. [§2.3/§4][master]. |
| [Identity][identity] | `N01`, `N02`, `N03`, `J01`, `J03`, `J04`, `J05`, `J06`, `J07`, `J08` | Уходит legacy Notification/People transport. Техническая доставка и cleanup переходят в Identity I4–I6, часть действий исключена. Применимые событие и очередь — R05/R06/R08, остальное по N/J/E. |
| [Identity][identity] | `E04` | Уходит legacy Notification/People transport. Техническая доставка и cleanup переходят в Identity I4–I6, часть действий исключена. Применимые событие и очередь — R05/R06/R08, остальное по N/J/E. |
| [Identity][identity] | `T01`, `T02`, `T03`, `T06`, `T10`, `G01`, `G02`, `G03`, `G04`, `G07` | Планируемые границы и вопросы Identity передаются K1.1 и реализации I; T03 относится к Billing K1.4. Технические Job/CLI не требуют shared RPC. |
| [Identity][identity] | `G08`, `G10` | Планируемые границы и вопросы Identity передаются K1.1 и реализации I; T03 относится к Billing K1.4. Технические Job/CLI не требуют shared RPC. |
| [Backoffice][bo] | `BO.CUR.OIDC`, `BO.CUR.PEOPLE.ACCOUNTS`, `BO.CUR.PEOPLE.COUNTRIES`, `BO.CUR.EDUCATION`, `BO.CUR.FOLIO`, `BO.TGT.BROWSER`, `BO.TGT.BFF`, `BO.TGT.BILLING`, `BO.TGT.ACCOUNT-DELETED` | Связи BFF/legacy ControlPanel и исключения. Применимые Identity, Folio, Fit и Billing RPC рассмотрены выше. Браузерные, аудит Backoffice, legacy Education и «Страны» собственного shared RPC не имеют. [§2.2/§2.7/§2.9][master]. |
| [Folio][fol] | `FOLIO.OHTTP · POST /client/v1/trials`, `FOLIO.OHTTP · POST /client/v1/activations`, `FOLIO.OHTTP · POST /client/v1/activations/browser/start`, `FOLIO.HTTP · GET /v1/me/desktop-activations/{id}`, `FOLIO.HTTP · POST /v1/me/desktop-activations/{id}/authorize`, `FOLIO.OHTTP · POST /client/v1/activations/browser/complete`, `FOLIO.OHTTP · POST /client/v1/validations`, `FOLIO.OHTTP · POST /client/v1/activations/release`, `FOLIO.OHTTP · POST /client/v1/errors`, `FOLIO.HTTP · POST /client/v1/ohttp/{key_id}` | Лицензирование Desktop и self кабинет остаются HTTPS у Folio. На M06/S4/S10 меняется модель v1 и снимается browser activation. Shared RPC этим браузерным/desktop действиям не назначается. [§2.9][master]. |
| [Folio][fol] | `FOLIO.HTTP · GET /v1/me/licenses`, `FOLIO.HTTP · DELETE /v1/me/licenses/{license}/activations/{activation}` | Лицензирование Desktop и self кабинет остаются HTTPS у Folio. На M06/S4/S10 меняется модель v1 и снимается browser activation. Shared RPC этим браузерным/desktop действиям не назначается. [§2.9][master]. |
| [Folio][fol] | `FOLIO.HTTP · POST /v1/checkouts`, `FOLIO.HTTP · POST /v1/payment-providers/{provider}/webhooks`, `FOLIO.HTTP · GET /v1/me/orders`, `FOLIO.HTTP · GET /v1/prices`, `FOLIO.HTTP · GET /v1/checkouts/availability`, `FOLIO.ADMIN.COMMERCE`, `FOLIO.TARGET.BILLING.CHECKOUT`, `FOLIO.TARGET.BILLING.PURCHASE_COMPLETED`, `FOLIO.TARGET.BILLING.PURCHASE_REVERSED` | S1 выводит прежние платежи Folio. Цели checkout/receipts/события и Billing Operations описаны выше; Цели B0 согласованы, точный интерфейс остаётся задачей K1.4 и L6/B6a. [§2.2/§2.9][master]. |
| [Folio][fol] | `FOLIO.HTTP · GET /v1/auth/google/start`, `FOLIO.HTTP · GET /v1/auth/google/callback`, `FOLIO.HTTP · GET /v1/auth/session`, `FOLIO.HTTP · DELETE /v1/auth/session`, `FOLIO.ADMIN.ENTRY` | Вход переходит в Identity, локальные callback и session остаются HTTPS у владельца, staff допуск — BFF/Identity M07. Целевые proof RPC — в карте. [§2.3/§2.9][master]. |
| [Folio][fol] | `FOLIO.ISSUE.DIRECT`, `FOLIO.MAIL.RECOVERY`, `FOLIO.MAIL.STAFF` | S2 выводит recovery mail. После S4 задача 17 (S5) переводит CLI на AccountId. Уведомление подарка переносится в Identity M08. Судьба старых staff-уведомлений остаётся у Identity/Backoffice. [Задача 07][folio07], [План задачи 07](../../../Elwark.Folio/docs/tasks/plans/2026-12-02-server-refactoring-plan.md#задача-17-s5-cli-issue-и-folio-release-лимиты-по-группам), [F2–F3][folio-plan]. |
| [Folio][fol] | `FOLIO.HTTP · GET /v1/releases`, `FOLIO.HTTP · GET /v1/releases/latest`, `FOLIO.HTTP · GET /v1/healthz`, `FOLIO.HTTP · GET /v1/readyz`, `FOLIO.RELEASE.PUBLISH`, `FOLIO.RELEASE.FEED` | Публичный HTTPS, мониторинг и подписанный издатель остаются отдельными границами Folio. Backoffice читает метаданные ReleaseService. [Задача 07][folio07]. |
| [Folio][fol] | `FOLIO.ADMIN.ACCOUNTS`, `FOLIO.ADMIN.LICENSING`, `FOLIO.ADMIN.CATALOG`, `FOLIO.ADMIN.AUDIT` | Подробные операции B0 связаны с прямой картой RPC; требования к ProductAccount и полям каталога уточняются на K1.1. Чтение журнала определено в §2.7 мастера. |
| [Fit][fit] | `fit.health.http`, `fit.frontend.entry`, `fit.ci.backend`, `fit.ci.frontend`, `fit.ci.deploy`, `fit.identity.oidc`, `fit.identity.browser.session`, `fit.identity.browser.links`, `fit.browser.read`, `fit.browser.sources` | Локальный Fit HTTPS/Google Health/CI. Identity OIDC остаётся HTTPS. Shared RPC неприменим к этому действию. [§2.2/§2.9][master]. |
| [Fit][fit] | `fit.browser.sync`, `fit.browser.health-deletion`, `fit.google.consent`, `fit.google.disconnect`, `fit.google.read`, `fit.google.webhook` | Локальный Fit HTTPS/Google Health/CI. Identity OIDC остаётся HTTPS. Shared RPC неприменим к этому действию. [§2.2/§2.9][master]. |
| [Fit][fit] | `fit.audit.read`, `fit.billing.offers`, `fit.billing.checkout.create`, `fit.billing.checkout.get`, `fit.billing.purchase.completed`, `fit.billing.purchase.reversed` | Billing цели и исключённые shared RPC показаны выше. Состав событий и permission mapping остаются в K1.1/K1.4. |

Для исходного `fit.operations.staff-proof` на K1.1 зафиксировано решение: Backoffice.Server использует
`GetAccessContext` для допуска, сессии и UV, а Fit проверяет делегированный токен и полномочия для операции.
Реализация Fit относится к H3, проверка допуска Backoffice — к M07.
[Сопоставление Fit](../../../Elwark.Fit/docs/implementation/consumer-inventory.md#проверка-допуска-fitoperationsstaff-proof).

<a id="открытые-сопоставления"></a>

## Согласованные сопоставления и работа после M00

- **Identity и Backoffice.** Прежние staff-правка профиля, ручное подтверждение и опровержение способов
  входа, действия с Email-соединением и срок блокировки исключены. Остаются чтение безопасных
  метаданных, отвязка Google/Microsoft с защитой последнего входа, чтение и замена ролей по матрице,
  ручная разблокировка, staff-удаление аккаунта и отзыв чужого ключа с проверками владельца. K1.1/I6/I7/B3
  применяют принятую политику, согласуют поля, wire-представление и проверяют guards.
  [CP-GAP-PROFILE/CONNECTIONS/BAN/DELETE][cp], [G06][identity], [Решения владельца][decisions].
- **Аудит.** Folio, Fit и Identity убирают черновые RPC журнала, Backoffice реализует общий HTTPS-вход и «Activity».
  Выдача ограничена объединением сервисов по назначенным управляющим ролям. Роли просмотра ничего не
  добавляют. Допуск проверяется до выдачи результатов независимо от фильтров клиента. [BO.TGT.AUDIT][bo], [Мастер §2.7][audit].
- **Folio.** Прежняя история проверок заменяется безопасными сведениями об устройствах лицензии с последней
  версией и временем. Список регистраций и статус старых ключей версий в деталях релиза удаляются.
  Сводка остаётся в Folio и выводит его лицензии, устройства, релизы и статистику версий. Из неё уходят
  плитки заказов, сотрудников и счётчики старого replay-хранилища. На K1.1/M08 закрепляются формы выдачи,
  безопасные поля, пагинация и границы `ProductAccountService` для локального бана Folio. [F-GAP-DESKTOP/VALIDATIONS/OVERVIEW][folpar].
- **Billing.** Цели B0 включают прежние заказы, цены, безопасные события, состояние и маршрутизацию
  провайдеров. K1.4/L6/B6a проверяют эквивалентность фильтров и агрегатов и защиту исходных заказов,
  включая снимок котировки, безопасное изменение активной цены и сохранение исторических данных.
  Назначение, принадлежащие Billing данные и права известны. [F-GAP-BILLING][folpar], [BILL-07–10][billing].
- **События, очередь и вызовы Fit.** Для G05 установлены владелец, известные подписчики удаления и
  условие Billing после L0. G08 и G09 определяют чтение своих чеков и безопасную очередь. Для G11 Fit
  требует `GetAccount` и `EnqueueMessage`. `BatchGetAccounts`, `GetAccountState` и `GetMessageStatus`
  остаются в целевом каталоге Identity, конкретный потребитель Fit и право вызова по ним не подтверждены.
  Точная матрица доставки и разрешений, границы `AuthorizeOperation`/`GetAccessContext`, поля, пределы
  сверяются в K1.1/K1.4, проверки поведения принадлежат владельцам сервисов. [G05/G08/G09/G11][identity], [Fit][fit], [поля](rpc-semantics.md#пробелы-k11).

## Воспроизведение

Из корня Contracts с тайм-аутом. Заголовки каталога сверяются по полному имени. Поля и теги сверяются
с дескриптором и строками исходников.

```sh
timeout 20 git rev-parse HEAD
timeout 20 git --no-optional-locks status --porcelain=v1 --untracked-files=all
timeout 20 git for-each-ref --format='%(refname:short) %(objectname)' refs/tags
timeout 20 rg --files proto -g '*.proto'
timeout 20 rg -n '^\s*rpc\s' proto -g '*.proto'
timeout 20 rg -n '^### /elwark\.' docs/RPC.md
```

В исходном указателе на канонические таблицы 369 уникальных ссылок (пара источник/ID). Folio 45 · Folio parity 107 · ControlPanel parity 41 · Backoffice 14 · Identity 121 · Fit 41.

Отпечаток исходного прохода — SHA-256 от отсортированных пар: путь от корня рабочей папки, NUL, байты файла, NUL.
Область Contracts включает все 27 proto, VERSION, исходные README/MIGRATION, каталог, CI, lock и
прочитанные инструменты/описания проверки. Область соседних репозиториев включает только использованные
канонические карты, источники и решения. Для переданных карт хешируются байты итоговых временных копий
под каноническими путями. Журнал M00 хранит перечень файлов, отслеживаемый статус по области и подробные SHA-256.

| Область | HEAD | Файлов | SHA-256 |
| --- | --- | ---: | --- |
| Elwark.Contracts | `099493bba56a23b7ec209eea0bf7880a11dbbd1b` | 42 | `b3a90cfe6522fea7dc2218431e22a92739258de7cb55bacbc04a509140679c0f` |
| Elwark.Identity | `d0082a7907380dda9cb9aaf02aed17094ff825c4` | 3 | `c01e5e7493e21033ec52b204f1a9e4fee5a9bfae087de7e76ee2efdcfe606810` |
| Elwark.Fit | `9af9b86e3b5a8b77ccd82d1448556f1a1ff4a291` | 1 | `07feae2d89ecd7f30ccb1e18d4706943c8c17fd63cb5c32beea75639471db3ef` |
| Elwark.Backoffice | `a81e4de2a6e93d82dfeb56738fd8596b827275d6` | 5 | `e5af13106ba65b2ac615511751c2117485b1b2552c441551bb643b0e45447ffb` |
| Elwark.Folio | `09667f3d8975da84089bccbf21dbedb89ff3e8e3` | 15 | `c33b64d6bb4edae1831fdd01f6b4d0a7ce11353047c7d872dce6297d91688648` |
| Мастер миграции, вне репозитория | Не применимо | 1 | `e4a5f2ee8e5e0932da3f66b83a9e385b64d0d41b7a4e8c948caa06a88f3370ff` |

Общий отпечаток 67 входов — `5b3396377d0c59abb9df218126449df351d7ae1677b87b8a9a1c8570af784eb7`.

[fol]: ../../../Elwark.Folio/docs/implementation/consumer-inventory.md
[folpar]: ../../../Elwark.Backoffice/docs/implementation/folio-parity.md
[cp]: ../../../Elwark.Backoffice/docs/implementation/controlpanel-parity.md
[bo]: ../../../Elwark.Backoffice/docs/implementation/consumer-inventory.md
[identity]: ../../../Elwark.Identity/docs/implementation/consumer-inventory.md
[fit]: ../../../Elwark.Fit/docs/implementation/consumer-inventory.md
[master]: ../../../ELWARK-MIGRATION.md
[folio-plan]: ../../../Elwark.Folio/docs/tasks/plans/2026-11-29-identity-backoffice-migration.md#f2-письма-через-identity-m08
[folio07]: ../../../Elwark.Folio/docs/tasks/07-server-refactoring.md
[bo-plan]: ../../../Elwark.Backoffice/docs/superpowers/plans/2026-11-29-unified-backoffice-migration.md
[gift]: ../../../Elwark.Folio/server-rust/crates/infrastructure/src/admin/data.rs#L203
[policy]: ../../../Elwark.Identity/docs/superpowers/specs/2026-11-29-grpc-api-catalog.md
[audit]: ../../../ELWARK-MIGRATION.md#27-audit
[decisions]: ../../../Elwark.Folio/docs/product/07-owner-decisions.md#m00-completion-decisions
[billing]: ../../../Elwark.Billing/docs/implementation/consumer-inventory.md#target
[billing-o0]: ../../../Elwark.Billing/docs/implementation/environment-inventory.md
