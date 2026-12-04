# Общий документ взаимодействия сервисов: gRPC

Документ поддерживается вручную и обязан совпадать с `proto/`: при изменении схемы он обновляется в том же изменении. Это декларации контрактов, а не развёрнутые серверы. Всего RPC: 62.

Правила: весь внутренний обмен — gRPC поверх TLS/HTTP2 (или h2c внутри приватной сети Railway, решается на O1); AccountId — десятичная строка; metadata — `authorization`, `traceparent`, `x-request-id`; ошибки — стандартный gRPC status и `ErrorDetail` в `elwark-error-bin`. Адреса доставки есть только в `ContactAdminService`. Необязательные enum-фильтры: поле отсутствует — фильтра нет, явное `UNSPECIFIED` — `INVALID_ARGUMENT`. Подробности и политики — [README](../README.md), семантика, лимиты, роли и audience — [CHANGELOG](../CHANGELOG.md).

Личность оператора в admin gRPC: Backoffice.Server обменивает токен сотрудника в Identity (token exchange) на короткоживущий делегированный токен с audience конкретного admin-API (`sub` — AccountId оператора, `act` — Backoffice.Server, роли в claim `role`) и передаёт его в `authorization`; actor из полей запроса не принимается. Audience, scope и имя claim утверждены владельцем 2026-12-04.

## Сводка

| Сервис | Файл | Реализует | Вызывает | RPC |
| --- | --- | --- | --- | --- |
| `elwark.fit.admin.v1.OperationsService` | [elwark/fit/admin/v1/operations_service.proto](../proto/elwark/fit/admin/v1/operations_service.proto) | Fit.Api | Backoffice.Server | 7 |
| `elwark.folio.admin.v1.CatalogService` | [elwark/folio/admin/v1/catalog_service.proto](../proto/elwark/folio/admin/v1/catalog_service.proto) | Folio server | Backoffice.Server | 3 |
| `elwark.folio.admin.v1.FeatureFlagService` | [elwark/folio/admin/v1/feature_flag_service.proto](../proto/elwark/folio/admin/v1/feature_flag_service.proto) | Folio server | Backoffice.Server | 5 |
| `elwark.folio.admin.v1.LicenseGroupService` | [elwark/folio/admin/v1/license_group_service.proto](../proto/elwark/folio/admin/v1/license_group_service.proto) | Folio server | Backoffice.Server | 5 |
| `elwark.folio.admin.v1.LicenseService` | [elwark/folio/admin/v1/license_service.proto](../proto/elwark/folio/admin/v1/license_service.proto) | Folio server | Backoffice.Server | 10 |
| `elwark.folio.admin.v1.OverviewService` | [elwark/folio/admin/v1/overview_service.proto](../proto/elwark/folio/admin/v1/overview_service.proto) | Folio server | Backoffice.Server | 1 |
| `elwark.folio.admin.v1.ReleaseService` | [elwark/folio/admin/v1/release_service.proto](../proto/elwark/folio/admin/v1/release_service.proto) | Folio server | Backoffice.Server | 4 |
| `elwark.identity.accounts.v1.AccountReadService` | [elwark/identity/accounts/v1/account_read_service.proto](../proto/elwark/identity/accounts/v1/account_read_service.proto) | Identity.Api | Folio, Fit | 3 |
| `elwark.identity.admin.v1.AccountAdminService` | [elwark/identity/admin/v1/account_admin_service.proto](../proto/elwark/identity/admin/v1/account_admin_service.proto) | Identity.Api | Backoffice.Server | 10 |
| `elwark.identity.admin.v1.ContactAdminService` | [elwark/identity/admin/v1/contact_admin_service.proto](../proto/elwark/identity/admin/v1/contact_admin_service.proto) | Identity.Api | Backoffice.Server | 1 |
| `elwark.identity.admin.v1.MessageAdminService` | [elwark/identity/admin/v1/message_admin_service.proto](../proto/elwark/identity/admin/v1/message_admin_service.proto) | Identity.Api | Backoffice.Server | 2 |
| `elwark.identity.admin.v1.IdentityOperationsService` | [elwark/identity/admin/v1/operations_service.proto](../proto/elwark/identity/admin/v1/operations_service.proto) | Identity.Api | Backoffice.Server | 4 |
| `elwark.identity.admin.v1.SessionAdminService` | [elwark/identity/admin/v1/session_admin_service.proto](../proto/elwark/identity/admin/v1/session_admin_service.proto) | Identity.Api | Backoffice.Server | 3 |
| `elwark.identity.events.v1.AccountEventsReceiverService` | [elwark/identity/events/v1/account_events_receiver_service.proto](../proto/elwark/identity/events/v1/account_events_receiver_service.proto) | каждый продукт-подписчик (Folio, Fit, Billing) | Identity.Worker | 1 |
| `elwark.identity.messaging.v1.MessagingService` | [elwark/identity/messaging/v1/messaging_service.proto](../proto/elwark/identity/messaging/v1/messaging_service.proto) | Identity.Api | Folio, Fit | 2 |
| `elwark.identity.security.v1.StaffAuthorizationService` | [elwark/identity/security/v1/staff_authorization_service.proto](../proto/elwark/identity/security/v1/staff_authorization_service.proto) | Identity.Api | Backoffice.Server | 1 |

## elwark.fit.admin.v1.OperationsService

Файл: [elwark/fit/admin/v1/operations_service.proto](../proto/elwark/fit/admin/v1/operations_service.proto)

- Реализует: Fit.Api. Вызывает: Backoffice.Server.
- Аутентификация: делегированный токен (token exchange), audience `fit-admin`.
- Чтение — роль `fit.viewer` или `fit.operator`; `RetrySyncJob` — роль `fit.operator` с проверкой `connection_revision`. Без health-значений, токенов и raw payload.

### /elwark.fit.admin.v1.OperationsService/ListConnections

Доступ: scope `fit.admin.read`, роль `fit.viewer` или `fit.operator`.

| Направление | Сообщение | Поля (номер: имя/тип) |
| --- | --- | --- |
| Запрос | `ListConnectionsRequest` | 1: `page` (elwark.common.v1.PageRequest); 2: `account_id` (optional elwark.common.v1.AccountId); 3: `provider_id` (optional string); 4: `state` (optional string) |
| Ответ | `ListConnectionsResponse` | 1: `items` (repeated ConnectionStatus); 2: `total` (int64); 3: `page` (int32); 4: `page_size` (int32) |

### /elwark.fit.admin.v1.OperationsService/GetConnection

Доступ: scope `fit.admin.read`, роль `fit.viewer` или `fit.operator`.

| Направление | Сообщение | Поля (номер: имя/тип) |
| --- | --- | --- |
| Запрос | `GetConnectionRequest` | 1: `connection_id` (elwark.common.v1.ResourceId) |
| Ответ | `GetConnectionResponse` | 1: `connection` (ConnectionStatus) |

### /elwark.fit.admin.v1.OperationsService/ListSyncJobs

Доступ: scope `fit.admin.read`, роль `fit.viewer` или `fit.operator`.

| Направление | Сообщение | Поля (номер: имя/тип) |
| --- | --- | --- |
| Запрос | `ListSyncJobsRequest` | 1: `page` (elwark.common.v1.PageRequest); 2: `connection_id` (optional elwark.common.v1.ResourceId); 3: `account_id` (optional elwark.common.v1.AccountId); 4: `status` (optional string); 5: `from` (elwark.common.v1.LocalDate); 6: `to` (elwark.common.v1.LocalDate) |
| Ответ | `ListSyncJobsResponse` | 1: `items` (repeated SyncJobStatus); 2: `total` (int64); 3: `page` (int32); 4: `page_size` (int32) |

### /elwark.fit.admin.v1.OperationsService/GetSyncJob

Доступ: scope `fit.admin.read`, роль `fit.viewer` или `fit.operator`.

| Направление | Сообщение | Поля (номер: имя/тип) |
| --- | --- | --- |
| Запрос | `GetSyncJobRequest` | 1: `job_id` (elwark.common.v1.ResourceId) |
| Ответ | `GetSyncJobResponse` | 1: `job` (SyncJobStatus) |

### /elwark.fit.admin.v1.OperationsService/RetrySyncJob

Доступ: scope `fit.admin.write`, роль `fit.operator`.

| Направление | Сообщение | Поля (номер: имя/тип) |
| --- | --- | --- |
| Запрос | `RetrySyncJobRequest` | 1: `job_id` (elwark.common.v1.ResourceId); 2: `connection_revision` (int64); 3: `mutation` (elwark.common.v1.MutationContext) |
| Ответ | `RetrySyncJobResponse` | 1: `job` (SyncJobStatus) |

### /elwark.fit.admin.v1.OperationsService/ListProviders

Доступ: scope `fit.admin.read`, роль `fit.viewer` или `fit.operator`.

| Направление | Сообщение | Поля (номер: имя/тип) |
| --- | --- | --- |
| Запрос | `ListProvidersRequest` | пусто |
| Ответ | `ListProvidersResponse` | 1: `providers` (repeated ProviderStatus) |

### /elwark.fit.admin.v1.OperationsService/GetProvider

Доступ: scope `fit.admin.read`, роль `fit.viewer` или `fit.operator`.

| Направление | Сообщение | Поля (номер: имя/тип) |
| --- | --- | --- |
| Запрос | `GetProviderRequest` | 1: `provider_id` (string) |
| Ответ | `GetProviderResponse` | 1: `provider` (ProviderStatus) |

## elwark.folio.admin.v1.CatalogService

Файл: [elwark/folio/admin/v1/catalog_service.proto](../proto/elwark/folio/admin/v1/catalog_service.proto)

- Реализует: Folio server. Вызывает: Backoffice.Server.
- Аутентификация: делегированный токен (token exchange), audience `folio-admin`.
- `sub` токена — actor, роли из claim `role`; маппинг — [CHANGELOG](../CHANGELOG.md), «Folio admin и Fit». Лимиты полей — «общие лимиты». Публикация релизов в gRPC не входит.

### /elwark.folio.admin.v1.CatalogService/ListProducts

Доступ: scope `folio.admin.read`, роль `folio.viewer` или `folio.admin`.

| Направление | Сообщение | Поля (номер: имя/тип) |
| --- | --- | --- |
| Запрос | `ListProductsRequest` | 1: `page` (elwark.common.v1.PageRequest) |
| Ответ | `ListProductsResponse` | 1: `items` (repeated Product); 2: `total` (int64); 3: `page` (int32); 4: `page_size` (int32) |

### /elwark.folio.admin.v1.CatalogService/GetProduct

Доступ: scope `folio.admin.read`, роль `folio.viewer` или `folio.admin`.

| Направление | Сообщение | Поля (номер: имя/тип) |
| --- | --- | --- |
| Запрос | `GetProductRequest` | 1: `product_id` (string) |
| Ответ | `GetProductResponse` | 1: `product` (Product) |

### /elwark.folio.admin.v1.CatalogService/UpdateProduct

Доступ: scope `folio.admin.write`, роль `folio.admin`.

| Направление | Сообщение | Поля (номер: имя/тип) |
| --- | --- | --- |
| Запрос | `UpdateProductRequest` | 1: `product_id` (string); 2: `patch` (ProductPatch); 3: `fields` (google.protobuf.FieldMask); 4: `mutation` (elwark.common.v1.MutationContext) |
| Ответ | `UpdateProductResponse` | 1: `product` (Product) |

## elwark.folio.admin.v1.FeatureFlagService

Файл: [elwark/folio/admin/v1/feature_flag_service.proto](../proto/elwark/folio/admin/v1/feature_flag_service.proto)

- Реализует: Folio server. Вызывает: Backoffice.Server.
- Аутентификация: делегированный токен (token exchange), audience `folio-admin`.
- `sub` токена — actor, роли из claim `role`; маппинг — [CHANGELOG](../CHANGELOG.md), «Folio admin и Fit». Лимиты полей — «общие лимиты». Публикация релизов в gRPC не входит.

### /elwark.folio.admin.v1.FeatureFlagService/ListFlags

Доступ: scope `folio.admin.read`, роль `folio.viewer` или `folio.admin`.

| Направление | Сообщение | Поля (номер: имя/тип) |
| --- | --- | --- |
| Запрос | `ListFlagsRequest` | 1: `page` (elwark.common.v1.PageRequest); 2: `product_id` (optional string) |
| Ответ | `ListFlagsResponse` | 1: `items` (repeated FeatureFlag); 2: `total` (int64); 3: `page` (int32); 4: `page_size` (int32) |

### /elwark.folio.admin.v1.FeatureFlagService/GetFlag

Доступ: scope `folio.admin.read`, роль `folio.viewer` или `folio.admin`.

| Направление | Сообщение | Поля (номер: имя/тип) |
| --- | --- | --- |
| Запрос | `GetFlagRequest` | 1: `flag_id` (string) |
| Ответ | `GetFlagResponse` | 1: `flag` (FeatureFlag) |

### /elwark.folio.admin.v1.FeatureFlagService/CreateFlag

Доступ: scope `folio.admin.write`, роль `folio.admin`.

| Направление | Сообщение | Поля (номер: имя/тип) |
| --- | --- | --- |
| Запрос | `CreateFlagRequest` | 1: `flag_id` (string); 2: `product_id` (string); 3: `name` (string); 4: `minimum_version` (optional string); 5: `maximum_version` (optional string); 6: `channels` (repeated string); 7: `mutation` (elwark.common.v1.MutationContext) |
| Ответ | `CreateFlagResponse` | 1: `flag` (FeatureFlag) |

### /elwark.folio.admin.v1.FeatureFlagService/UpdateFlag

Доступ: scope `folio.admin.write`, роль `folio.admin`.

| Направление | Сообщение | Поля (номер: имя/тип) |
| --- | --- | --- |
| Запрос | `UpdateFlagRequest` | 1: `flag_id` (string); 2: `patch` (FeatureFlagPatch); 3: `fields` (google.protobuf.FieldMask); 4: `mutation` (elwark.common.v1.MutationContext) |
| Ответ | `UpdateFlagResponse` | 1: `flag` (FeatureFlag) |

### /elwark.folio.admin.v1.FeatureFlagService/DeleteFlag

Доступ: scope `folio.admin.write`, роль `folio.admin`.

| Направление | Сообщение | Поля (номер: имя/тип) |
| --- | --- | --- |
| Запрос | `DeleteFlagRequest` | 1: `flag_id` (string); 2: `mutation` (elwark.common.v1.MutationContext) |
| Ответ | `DeleteFlagResponse` | 1: `receipt` (elwark.common.v1.MutationReceipt) |

## elwark.folio.admin.v1.LicenseGroupService

Файл: [elwark/folio/admin/v1/license_group_service.proto](../proto/elwark/folio/admin/v1/license_group_service.proto)

- Реализует: Folio server. Вызывает: Backoffice.Server.
- Аутентификация: делегированный токен (token exchange), audience `folio-admin`.
- `sub` токена — actor, роли из claim `role`; маппинг — [CHANGELOG](../CHANGELOG.md), «Folio admin и Fit». Лимиты полей — «общие лимиты». Публикация релизов в gRPC не входит.

### /elwark.folio.admin.v1.LicenseGroupService/ListGroups

Доступ: scope `folio.admin.read`, роль `folio.viewer` или `folio.admin`.

| Направление | Сообщение | Поля (номер: имя/тип) |
| --- | --- | --- |
| Запрос | `ListGroupsRequest` | 1: `page` (elwark.common.v1.PageRequest); 2: `product_id` (optional string) |
| Ответ | `ListGroupsResponse` | 1: `items` (repeated LicenseGroup); 2: `total` (int64); 3: `page` (int32); 4: `page_size` (int32) |

### /elwark.folio.admin.v1.LicenseGroupService/GetGroup

Доступ: scope `folio.admin.read`, роль `folio.viewer` или `folio.admin`.

| Направление | Сообщение | Поля (номер: имя/тип) |
| --- | --- | --- |
| Запрос | `GetGroupRequest` | 1: `group_id` (elwark.common.v1.ResourceId) |
| Ответ | `GetGroupResponse` | 1: `group` (LicenseGroup) |

### /elwark.folio.admin.v1.LicenseGroupService/CreateGroup

Доступ: scope `folio.admin.write`, роль `folio.admin`.

| Направление | Сообщение | Поля (номер: имя/тип) |
| --- | --- | --- |
| Запрос | `CreateGroupRequest` | 1: `product_id` (string); 2: `name` (string); 3: `mutation` (elwark.common.v1.MutationContext) |
| Ответ | `CreateGroupResponse` | 1: `group` (LicenseGroup) |

### /elwark.folio.admin.v1.LicenseGroupService/UpdateGroup

Доступ: scope `folio.admin.write`, роль `folio.admin`.

| Направление | Сообщение | Поля (номер: имя/тип) |
| --- | --- | --- |
| Запрос | `UpdateGroupRequest` | 1: `group_id` (elwark.common.v1.ResourceId); 2: `name` (string); 3: `rules` (repeated GroupRule); 4: `fields` (google.protobuf.FieldMask); 5: `mutation` (elwark.common.v1.MutationContext) |
| Ответ | `UpdateGroupResponse` | 1: `group` (LicenseGroup) |

### /elwark.folio.admin.v1.LicenseGroupService/DeleteGroup

Доступ: scope `folio.admin.write`, роль `folio.admin`.

| Направление | Сообщение | Поля (номер: имя/тип) |
| --- | --- | --- |
| Запрос | `DeleteGroupRequest` | 1: `group_id` (elwark.common.v1.ResourceId); 2: `mutation` (elwark.common.v1.MutationContext) |
| Ответ | `DeleteGroupResponse` | 1: `receipt` (elwark.common.v1.MutationReceipt) |

## elwark.folio.admin.v1.LicenseService

Файл: [elwark/folio/admin/v1/license_service.proto](../proto/elwark/folio/admin/v1/license_service.proto)

- Реализует: Folio server. Вызывает: Backoffice.Server.
- Аутентификация: делегированный токен (token exchange), audience `folio-admin`.
- `sub` токена — actor, роли из claim `role`; маппинг — [CHANGELOG](../CHANGELOG.md), «Folio admin и Fit». Лимиты полей — «общие лимиты». Публикация релизов в gRPC не входит.

### /elwark.folio.admin.v1.LicenseService/ListLicenses

Доступ: scope `folio.admin.read`, роль `folio.viewer` или `folio.admin`.

| Направление | Сообщение | Поля (номер: имя/тип) |
| --- | --- | --- |
| Запрос | `ListLicensesRequest` | 1: `page` (elwark.common.v1.PageRequest); 2: `status` (optional LicenseStatus); 3: `kind` (optional LicenseKind); 4: `account_id` (optional elwark.common.v1.AccountId) |
| Ответ | `ListLicensesResponse` | 1: `items` (repeated LicenseSummary); 2: `total` (int64); 3: `page` (int32); 4: `page_size` (int32) |

### /elwark.folio.admin.v1.LicenseService/GetLicense

Доступ: scope `folio.admin.read`, роль `folio.viewer` или `folio.admin`.

| Направление | Сообщение | Поля (номер: имя/тип) |
| --- | --- | --- |
| Запрос | `GetLicenseRequest` | 1: `license_id` (elwark.common.v1.ResourceId) |
| Ответ | `GetLicenseResponse` | 1: `license` (LicenseDetails) |

### /elwark.folio.admin.v1.LicenseService/IssueGift

Доступ: scope `folio.admin.write`, роль `folio.admin`.

| Направление | Сообщение | Поля (номер: имя/тип) |
| --- | --- | --- |
| Запрос | `IssueGiftRequest` | 1: `recipient_account_id` (elwark.common.v1.AccountId); 2: `product_id` (string); 3: `major_version` (int32); 4: `seats` (optional int32); 5: `mutation` (elwark.common.v1.MutationContext) |
| Ответ | `IssueGiftResponse` | 1: `license` (LicenseSummary) |

### /elwark.folio.admin.v1.LicenseService/RevokeLicense

Доступ: scope `folio.admin.write`, роль `folio.admin`.

| Направление | Сообщение | Поля (номер: имя/тип) |
| --- | --- | --- |
| Запрос | `RevokeLicenseRequest` | 1: `license_id` (elwark.common.v1.ResourceId); 2: `mutation` (elwark.common.v1.MutationContext) |
| Ответ | `RevokeLicenseResponse` | 1: `license` (LicenseSummary) |

### /elwark.folio.admin.v1.LicenseService/AssignLicenseGroup

Доступ: scope `folio.admin.write`, роль `folio.admin`.

| Направление | Сообщение | Поля (номер: имя/тип) |
| --- | --- | --- |
| Запрос | `AssignLicenseGroupRequest` | 1: `license_id` (elwark.common.v1.ResourceId); 2: `group_id` (elwark.common.v1.ResourceId); 3: `mutation` (elwark.common.v1.MutationContext) |
| Ответ | `AssignLicenseGroupResponse` | 1: `license` (LicenseSummary) |

### /elwark.folio.admin.v1.LicenseService/ListFeatureOverrides

Доступ: scope `folio.admin.read`, роль `folio.viewer` или `folio.admin`.

| Направление | Сообщение | Поля (номер: имя/тип) |
| --- | --- | --- |
| Запрос | `ListFeatureOverridesRequest` | 1: `license_id` (elwark.common.v1.ResourceId); 2: `page` (elwark.common.v1.PageRequest) |
| Ответ | `ListFeatureOverridesResponse` | 1: `items` (repeated FeatureOverride); 2: `total` (int64); 3: `page` (int32); 4: `page_size` (int32) |

### /elwark.folio.admin.v1.LicenseService/SetFeatureOverride

Доступ: scope `folio.admin.write`, роль `folio.admin`.

| Направление | Сообщение | Поля (номер: имя/тип) |
| --- | --- | --- |
| Запрос | `SetFeatureOverrideRequest` | 1: `license_id` (elwark.common.v1.ResourceId); 2: `override` (FeatureOverride); 3: `mutation` (elwark.common.v1.MutationContext) |
| Ответ | `SetFeatureOverrideResponse` | 1: `override` (FeatureOverride) |

### /elwark.folio.admin.v1.LicenseService/ClearFeatureOverride

Доступ: scope `folio.admin.write`, роль `folio.admin`.

| Направление | Сообщение | Поля (номер: имя/тип) |
| --- | --- | --- |
| Запрос | `ClearFeatureOverrideRequest` | 1: `license_id` (elwark.common.v1.ResourceId); 2: `flag_id` (string); 3: `mutation` (elwark.common.v1.MutationContext) |
| Ответ | `ClearFeatureOverrideResponse` | 1: `receipt` (elwark.common.v1.MutationReceipt) |

### /elwark.folio.admin.v1.LicenseService/PreviewFeatureAccess

Доступ: scope `folio.admin.read`, роль `folio.viewer` или `folio.admin`.

| Направление | Сообщение | Поля (номер: имя/тип) |
| --- | --- | --- |
| Запрос | `PreviewFeatureAccessRequest` | 1: `license_id` (elwark.common.v1.ResourceId); 2: `version` (string); 3: `channel` (optional string) |
| Ответ | `PreviewFeatureAccessResponse` | 1: `effective_features` (repeated EffectiveFeature) |

### /elwark.folio.admin.v1.LicenseService/ListLicenseDevices

Доступ: scope `folio.admin.read`, роль `folio.viewer` или `folio.admin`.

| Направление | Сообщение | Поля (номер: имя/тип) |
| --- | --- | --- |
| Запрос | `ListLicenseDevicesRequest` | 1: `license_id` (elwark.common.v1.ResourceId); 2: `page` (elwark.common.v1.PageRequest) |
| Ответ | `ListLicenseDevicesResponse` | 1: `items` (repeated LicenseDeviceSummary); 2: `total` (int64); 3: `page` (int32); 4: `page_size` (int32) |

## elwark.folio.admin.v1.OverviewService

Файл: [elwark/folio/admin/v1/overview_service.proto](../proto/elwark/folio/admin/v1/overview_service.proto)

- Реализует: Folio server. Вызывает: Backoffice.Server.
- Аутентификация: делегированный токен (token exchange), audience `folio-admin`.
- `sub` токена — actor, роли из claim `role`; маппинг — [CHANGELOG](../CHANGELOG.md), «Folio admin и Fit». Лимиты полей — «общие лимиты». Публикация релизов в gRPC не входит.

### /elwark.folio.admin.v1.OverviewService/GetOverview

Доступ: scope `folio.admin.read`, роль `folio.viewer` или `folio.admin`.

| Направление | Сообщение | Поля (номер: имя/тип) |
| --- | --- | --- |
| Запрос | `GetOverviewRequest` | 1: `from` (elwark.common.v1.LocalDate); 2: `to` (elwark.common.v1.LocalDate) |
| Ответ | `GetOverviewResponse` | 1: `active_licenses` (int64); 2: `active_devices` (int64); 3: `service_state` (string); 4: `version_stats` (repeated VersionStat) |

## elwark.folio.admin.v1.ReleaseService

Файл: [elwark/folio/admin/v1/release_service.proto](../proto/elwark/folio/admin/v1/release_service.proto)

- Реализует: Folio server. Вызывает: Backoffice.Server.
- Аутентификация: делегированный токен (token exchange), audience `folio-admin`.
- `sub` токена — actor, роли из claim `role`; маппинг — [CHANGELOG](../CHANGELOG.md), «Folio admin и Fit». Лимиты полей — «общие лимиты». Публикация релизов в gRPC не входит.

### /elwark.folio.admin.v1.ReleaseService/ListReleases

Доступ: scope `folio.admin.read`, роль `folio.viewer` или `folio.admin`.

| Направление | Сообщение | Поля (номер: имя/тип) |
| --- | --- | --- |
| Запрос | `ListReleasesRequest` | 1: `page` (elwark.common.v1.PageRequest); 2: `product_id` (optional string); 3: `channel` (optional string); 4: `status` (optional ReleaseStatus) |
| Ответ | `ListReleasesResponse` | 1: `items` (repeated ReleaseSummary); 2: `total` (int64); 3: `page` (int32); 4: `page_size` (int32) |

### /elwark.folio.admin.v1.ReleaseService/GetRelease

Доступ: scope `folio.admin.read`, роль `folio.viewer` или `folio.admin`.

| Направление | Сообщение | Поля (номер: имя/тип) |
| --- | --- | --- |
| Запрос | `GetReleaseRequest` | 1: `release_id` (elwark.common.v1.ResourceId) |
| Ответ | `GetReleaseResponse` | 1: `release` (ReleaseDetails) |

### /elwark.folio.admin.v1.ReleaseService/ListArtifacts

Доступ: scope `folio.admin.read`, роль `folio.viewer` или `folio.admin`.

| Направление | Сообщение | Поля (номер: имя/тип) |
| --- | --- | --- |
| Запрос | `ListArtifactsRequest` | 1: `page` (elwark.common.v1.PageRequest); 2: `release_id` (optional elwark.common.v1.ResourceId) |
| Ответ | `ListArtifactsResponse` | 1: `items` (repeated ArtifactSummary); 2: `total` (int64); 3: `page` (int32); 4: `page_size` (int32) |

### /elwark.folio.admin.v1.ReleaseService/ListStorageCleanup

Доступ: scope `folio.admin.read`, роль `folio.viewer` или `folio.admin`.

| Направление | Сообщение | Поля (номер: имя/тип) |
| --- | --- | --- |
| Запрос | `ListStorageCleanupRequest` | 1: `page` (elwark.common.v1.PageRequest); 2: `status` (optional CleanupStatus) |
| Ответ | `ListStorageCleanupResponse` | 1: `items` (repeated CleanupSummary); 2: `total` (int64); 3: `page` (int32); 4: `page_size` (int32) |

## elwark.identity.accounts.v1.AccountReadService

Файл: [elwark/identity/accounts/v1/account_read_service.proto](../proto/elwark/identity/accounts/v1/account_read_service.proto)

- Реализует: Identity.Api. Вызывает: Folio, Fit.
- Аутентификация: audience `identity-accounts`, scope `identity.accounts.read`.
- Безопасный профиль и состояние без адресов, внешних идентификаторов и ролей. `GetAccount` не создаёт аккаунт. `BatchGetAccounts` — до 100 id с порядком входа. Deadlines: чтение 2 с, batch 3 с.

### /elwark.identity.accounts.v1.AccountReadService/GetAccount

| Направление | Сообщение | Поля (номер: имя/тип) |
| --- | --- | --- |
| Запрос | `GetAccountRequest` | 1: `account_id` (elwark.common.v1.AccountId) |
| Ответ | `GetAccountResponse` | 1: `account` (AccountSummary) |

### /elwark.identity.accounts.v1.AccountReadService/BatchGetAccounts

| Направление | Сообщение | Поля (номер: имя/тип) |
| --- | --- | --- |
| Запрос | `BatchGetAccountsRequest` | 1: `account_ids` (repeated elwark.common.v1.AccountId) |
| Ответ | `BatchGetAccountsResponse` | 1: `results` (repeated AccountLookupResult) |

### /elwark.identity.accounts.v1.AccountReadService/GetAccountState

| Направление | Сообщение | Поля (номер: имя/тип) |
| --- | --- | --- |
| Запрос | `GetAccountStateRequest` | 1: `account_id` (elwark.common.v1.AccountId) |
| Ответ | `GetAccountStateResponse` | 1: `state` (AccountDeliveryState) |

## elwark.identity.admin.v1.AccountAdminService

Файл: [elwark/identity/admin/v1/account_admin_service.proto](../proto/elwark/identity/admin/v1/account_admin_service.proto)

- Реализует: Identity.Api. Вызывает: Backoffice.Server.
- Аутентификация: делегированный токен (token exchange), audience `identity-admin`.
- Таблица «роль и scope → RPC» — [CHANGELOG](../CHANGELOG.md), «Identity admin (permission mapping)». Записи требуют step-up UV; мутации идемпотентны по `mutation_id`.

### /elwark.identity.admin.v1.AccountAdminService/ListAccounts

Доступ: scope `identity.admin.accounts.read`.

| Направление | Сообщение | Поля (номер: имя/тип) |
| --- | --- | --- |
| Запрос | `ListAccountsRequest` | 1: `page` (elwark.common.v1.PageRequest); 2: `state` (optional string) |
| Ответ | `ListAccountsResponse` | 1: `items` (repeated AdminAccount); 2: `total` (int64); 3: `page` (int32); 4: `page_size` (int32) |

### /elwark.identity.admin.v1.AccountAdminService/GetAccount

Доступ: scope `identity.admin.accounts.read`.

| Направление | Сообщение | Поля (номер: имя/тип) |
| --- | --- | --- |
| Запрос | `GetAccountRequest` | 1: `account_id` (elwark.common.v1.AccountId) |
| Ответ | `GetAccountResponse` | 1: `account` (AdminAccount) |

### /elwark.identity.admin.v1.AccountAdminService/UpdateAccount

Доступ: scope `identity.admin.accounts.write`.

| Направление | Сообщение | Поля (номер: имя/тип) |
| --- | --- | --- |
| Запрос | `UpdateAccountRequest` | 1: `account_id` (elwark.common.v1.AccountId); 2: `patch` (AccountProfilePatch); 3: `fields` (google.protobuf.FieldMask); 4: `mutation` (elwark.common.v1.MutationContext) |
| Ответ | `UpdateAccountResponse` | 1: `account` (AdminAccount) |

### /elwark.identity.admin.v1.AccountAdminService/BlockAccount

Доступ: scope `identity.admin.accounts.write`.

| Направление | Сообщение | Поля (номер: имя/тип) |
| --- | --- | --- |
| Запрос | `BlockAccountRequest` | 1: `account_id` (elwark.common.v1.AccountId); 2: `blocked_until` (google.protobuf.Timestamp); 3: `mutation` (elwark.common.v1.MutationContext) |
| Ответ | `BlockAccountResponse` | 1: `account` (AdminAccount) |

### /elwark.identity.admin.v1.AccountAdminService/UnblockAccount

Доступ: scope `identity.admin.accounts.write`.

| Направление | Сообщение | Поля (номер: имя/тип) |
| --- | --- | --- |
| Запрос | `UnblockAccountRequest` | 1: `account_id` (elwark.common.v1.AccountId); 2: `mutation` (elwark.common.v1.MutationContext) |
| Ответ | `UnblockAccountResponse` | 1: `account` (AdminAccount) |

### /elwark.identity.admin.v1.AccountAdminService/DeleteAccount

Доступ: scope `identity.admin.accounts.write`.

| Направление | Сообщение | Поля (номер: имя/тип) |
| --- | --- | --- |
| Запрос | `DeleteAccountRequest` | 1: `account_id` (elwark.common.v1.AccountId); 2: `mutation` (elwark.common.v1.MutationContext) |
| Ответ | `DeleteAccountResponse` | 1: `receipt` (elwark.common.v1.MutationReceipt) |

### /elwark.identity.admin.v1.AccountAdminService/ListExternalIdentities

Доступ: scope `identity.admin.accounts.read`.

| Направление | Сообщение | Поля (номер: имя/тип) |
| --- | --- | --- |
| Запрос | `ListExternalIdentitiesRequest` | 1: `account_id` (elwark.common.v1.AccountId); 2: `page` (elwark.common.v1.PageRequest) |
| Ответ | `ListExternalIdentitiesResponse` | 1: `items` (repeated ExternalIdentitySummary); 2: `total` (int64); 3: `page` (int32); 4: `page_size` (int32) |

### /elwark.identity.admin.v1.AccountAdminService/UnlinkExternalIdentity

Доступ: scope `identity.admin.accounts.write`.

| Направление | Сообщение | Поля (номер: имя/тип) |
| --- | --- | --- |
| Запрос | `UnlinkExternalIdentityRequest` | 1: `account_id` (elwark.common.v1.AccountId); 2: `identity_id` (elwark.common.v1.ResourceId); 3: `mutation` (elwark.common.v1.MutationContext) |
| Ответ | `UnlinkExternalIdentityResponse` | 1: `receipt` (elwark.common.v1.MutationReceipt) |

### /elwark.identity.admin.v1.AccountAdminService/GetAccountRoles

Доступ: scope `identity.admin.accounts.read`.

| Направление | Сообщение | Поля (номер: имя/тип) |
| --- | --- | --- |
| Запрос | `GetAccountRolesRequest` | 1: `account_id` (elwark.common.v1.AccountId) |
| Ответ | `GetAccountRolesResponse` | 1: `roles` (AccountRoles) |

### /elwark.identity.admin.v1.AccountAdminService/ReplaceAccountRoles

Доступ: scope `identity.admin.roles.write`, только роль `identity.owner`.

| Направление | Сообщение | Поля (номер: имя/тип) |
| --- | --- | --- |
| Запрос | `ReplaceAccountRolesRequest` | 1: `account_id` (elwark.common.v1.AccountId); 2: `roles` (repeated string); 3: `mutation` (elwark.common.v1.MutationContext) |
| Ответ | `ReplaceAccountRolesResponse` | 1: `roles` (AccountRoles) |

## elwark.identity.admin.v1.ContactAdminService

Файл: [elwark/identity/admin/v1/contact_admin_service.proto](../proto/elwark/identity/admin/v1/contact_admin_service.proto)

- Реализует: Identity.Api. Вызывает: Backoffice.Server.
- Аутентификация: делегированный токен (token exchange), audience `identity-admin`.
- Таблица «роль и scope → RPC» — [CHANGELOG](../CHANGELOG.md), «Identity admin (permission mapping)». Только чтение.

### /elwark.identity.admin.v1.ContactAdminService/ListContactPoints

Доступ: scope `identity.admin.contacts.read`.

| Направление | Сообщение | Поля (номер: имя/тип) |
| --- | --- | --- |
| Запрос | `ListContactPointsRequest` | 1: `account_id` (elwark.common.v1.AccountId); 2: `page` (elwark.common.v1.PageRequest) |
| Ответ | `ListContactPointsResponse` | 1: `items` (repeated ContactPoint); 2: `total` (int64); 3: `page` (int32); 4: `page_size` (int32) |

## elwark.identity.admin.v1.MessageAdminService

Файл: [elwark/identity/admin/v1/message_admin_service.proto](../proto/elwark/identity/admin/v1/message_admin_service.proto)

- Реализует: Identity.Api. Вызывает: Backoffice.Server.
- Аутентификация: делегированный токен (token exchange), audience `identity-admin`.
- Таблица «роль и scope → RPC» — [CHANGELOG](../CHANGELOG.md), «Identity admin (permission mapping)». Только чтение.

### /elwark.identity.admin.v1.MessageAdminService/ListMessageRequests

Доступ: scope `identity.admin.messages.read`.

| Направление | Сообщение | Поля (номер: имя/тип) |
| --- | --- | --- |
| Запрос | `ListMessageRequestsRequest` | 1: `page` (elwark.common.v1.PageRequest); 2: `application_id` (optional string); 3: `account_id` (optional elwark.common.v1.AccountId); 4: `status` (optional elwark.identity.messaging.v1.MessageStatus) |
| Ответ | `ListMessageRequestsResponse` | 1: `items` (repeated MessageRequestSummary); 2: `total` (int64); 3: `page` (int32); 4: `page_size` (int32) |

### /elwark.identity.admin.v1.MessageAdminService/GetMessageRequest

Доступ: scope `identity.admin.messages.read`.

| Направление | Сообщение | Поля (номер: имя/тип) |
| --- | --- | --- |
| Запрос | `GetMessageRequestRequest` | 1: `message_id` (elwark.common.v1.ResourceId) |
| Ответ | `GetMessageRequestResponse` | 1: `message` (MessageRequestSummary) |

## elwark.identity.admin.v1.IdentityOperationsService

Файл: [elwark/identity/admin/v1/operations_service.proto](../proto/elwark/identity/admin/v1/operations_service.proto)

- Реализует: Identity.Api. Вызывает: Backoffice.Server.
- Аутентификация: делегированный токен (token exchange), audience `identity-admin`.
- Таблица «роль и scope → RPC» — [CHANGELOG](../CHANGELOG.md), «Identity admin (permission mapping)». Только чтение.

### /elwark.identity.admin.v1.IdentityOperationsService/ListWorkers

Доступ: scope `identity.admin.workers.read`.

| Направление | Сообщение | Поля (номер: имя/тип) |
| --- | --- | --- |
| Запрос | `ListWorkersRequest` | пусто |
| Ответ | `ListWorkersResponse` | 1: `workers` (repeated WorkerSummary) |

### /elwark.identity.admin.v1.IdentityOperationsService/GetMessageQueueOverview

Доступ: scope `identity.admin.workers.read`.

| Направление | Сообщение | Поля (номер: имя/тип) |
| --- | --- | --- |
| Запрос | `GetMessageQueueOverviewRequest` | пусто |
| Ответ | `GetMessageQueueOverviewResponse` | 1: `queued` (int64); 2: `retrying` (int64); 3: `oldest_due_age_seconds` (optional int64) |

### /elwark.identity.admin.v1.IdentityOperationsService/ListClients

Доступ: scope `identity.admin.clients.read`.

| Направление | Сообщение | Поля (номер: имя/тип) |
| --- | --- | --- |
| Запрос | `ListClientsRequest` | 1: `page` (elwark.common.v1.PageRequest) |
| Ответ | `ListClientsResponse` | 1: `items` (repeated ClientSummary); 2: `total` (int64); 3: `page` (int32); 4: `page_size` (int32) |

### /elwark.identity.admin.v1.IdentityOperationsService/GetClient

Доступ: scope `identity.admin.clients.read`.

| Направление | Сообщение | Поля (номер: имя/тип) |
| --- | --- | --- |
| Запрос | `GetClientRequest` | 1: `client_id` (string) |
| Ответ | `GetClientResponse` | 1: `client` (ClientSummary) |

## elwark.identity.admin.v1.SessionAdminService

Файл: [elwark/identity/admin/v1/session_admin_service.proto](../proto/elwark/identity/admin/v1/session_admin_service.proto)

- Реализует: Identity.Api. Вызывает: Backoffice.Server.
- Аутентификация: делегированный токен (token exchange), audience `identity-admin`.
- Таблица «роль и scope → RPC» — [CHANGELOG](../CHANGELOG.md), «Identity admin (permission mapping)». Записи требуют step-up UV; мутации идемпотентны по `mutation_id`.

### /elwark.identity.admin.v1.SessionAdminService/RevokeAccountSessions

Доступ: scope `identity.admin.sessions.revoke`.

| Направление | Сообщение | Поля (номер: имя/тип) |
| --- | --- | --- |
| Запрос | `RevokeAccountSessionsRequest` | 1: `account_id` (elwark.common.v1.AccountId); 2: `mutation` (elwark.common.v1.MutationContext) |
| Ответ | `RevokeAccountSessionsResponse` | 1: `receipt` (elwark.common.v1.MutationReceipt) |

### /elwark.identity.admin.v1.SessionAdminService/ListPasskeys

Доступ: scope `identity.admin.accounts.read`.

| Направление | Сообщение | Поля (номер: имя/тип) |
| --- | --- | --- |
| Запрос | `ListPasskeysRequest` | 1: `account_id` (elwark.common.v1.AccountId); 2: `page` (elwark.common.v1.PageRequest) |
| Ответ | `ListPasskeysResponse` | 1: `items` (repeated PasskeySummary); 2: `total` (int64); 3: `page` (int32); 4: `page_size` (int32) |

### /elwark.identity.admin.v1.SessionAdminService/RevokePasskey

Доступ: scope `identity.admin.sessions.revoke`.

| Направление | Сообщение | Поля (номер: имя/тип) |
| --- | --- | --- |
| Запрос | `RevokePasskeyRequest` | 1: `account_id` (elwark.common.v1.AccountId); 2: `credential_id` (elwark.common.v1.ResourceId); 3: `mutation` (elwark.common.v1.MutationContext) |
| Ответ | `RevokePasskeyResponse` | 1: `receipt` (elwark.common.v1.MutationReceipt) |

## elwark.identity.events.v1.AccountEventsReceiverService

Файл: [elwark/identity/events/v1/account_events_receiver_service.proto](../proto/elwark/identity/events/v1/account_events_receiver_service.proto)

- Реализует: каждый продукт-подписчик (Folio, Fit, Billing). Вызывает: Identity.Worker.
- Аутентификация: machine-токен Identity.Worker; audience и scope: Folio `folio-events` / `folio.account-events.receive`, Fit `fit-events` / `fit.account-events.receive`, Billing — вместе с K1.4.
- ACK означает durable receive/apply, не physical purge. Тип события определяется вариантом oneof (`elwark.identity.account.<событие>.v1`). Retry раз в минуту до ACK.

### /elwark.identity.events.v1.AccountEventsReceiverService/DeliverAccountEvent

| Направление | Сообщение | Поля (номер: имя/тип) |
| --- | --- | --- |
| Запрос | `DeliverAccountEventRequest` | 1: `event` (AccountEvent) |
| Ответ | `DeliverAccountEventResponse` | 1: `event_id` (string); 2: `outcome` (DeliveryAckOutcome) |

## elwark.identity.messaging.v1.MessagingService

Файл: [elwark/identity/messaging/v1/messaging_service.proto](../proto/elwark/identity/messaging/v1/messaging_service.proto)

- Реализует: Identity.Api. Вызывает: Folio, Fit.
- Аутентификация: audience `identity-messaging`.
- Готовый content и обязательный `scheduled_at`; first accepted wins по (caller, `idempotency_key`); статус pending/sent/not_found. Лимиты, ошибки и deadlines — [CHANGELOG](../CHANGELOG.md), «Semantic notes: сообщения».

### /elwark.identity.messaging.v1.MessagingService/EnqueueMessage

Доступ: scope `identity.messages.send`.

| Направление | Сообщение | Поля (номер: имя/тип) |
| --- | --- | --- |
| Запрос | `EnqueueMessageRequest` | 1: `account_id` (elwark.common.v1.AccountId); 2: `idempotency_key` (string); 3: `scheduled_at` (google.protobuf.Timestamp); 10: `email` (oneof content EmailContent) |
| Ответ | `EnqueueMessageResponse` | 1: `message_id` (elwark.common.v1.ResourceId); 2: `status` (MessageStatus); 3: `accepted_at` (google.protobuf.Timestamp); 4: `replayed` (bool) |

### /elwark.identity.messaging.v1.MessagingService/GetMessageStatus

Доступ: scope `identity.messages.read-own`.

| Направление | Сообщение | Поля (номер: имя/тип) |
| --- | --- | --- |
| Запрос | `GetMessageStatusRequest` | 1: `message_id` (elwark.common.v1.ResourceId) |
| Ответ | `GetMessageStatusResponse` | 1: `message_id` (elwark.common.v1.ResourceId); 2: `status` (MessageStatus); 3: `processed_at` (google.protobuf.Timestamp) |

## elwark.identity.security.v1.StaffAuthorizationService

Файл: [elwark/identity/security/v1/staff_authorization_service.proto](../proto/elwark/identity/security/v1/staff_authorization_service.proto)

- Реализует: Identity.Api. Вызывает: Backoffice.Server.
- Аутентификация: делегированный токен, audience `identity-staff`, scope `identity.staff.context`.
- Допуск Identity, staff session и UV; без ролей и product permissions. Вызывается на каждом защищённом запросе, кеша нет. Значения `error_code` и окно step-up — CHANGELOG, «личность оператора и допуск».

### /elwark.identity.security.v1.StaffAuthorizationService/GetAccessContext

| Направление | Сообщение | Поля (номер: имя/тип) |
| --- | --- | --- |
| Запрос | `GetAccessContextRequest` | пусто |
| Ответ | `GetAccessContextResponse` | 1: `admitted` (bool); 2: `account_id` (elwark.common.v1.AccountId); 3: `staff_session_id` (elwark.common.v1.ResourceId); 4: `user_verified` (bool); 5: `user_verified_at` (google.protobuf.Timestamp); 6: `session_expires_at` (google.protobuf.Timestamp); 7: `decided_at` (google.protobuf.Timestamp); 8: `error_code` (optional string) |

## Enum

| Enum | Значения |
| --- | --- |
| `elwark.folio.admin.v1.CleanupStatus` | `CLEANUP_STATUS_UNSPECIFIED`=0, `CLEANUP_STATUS_PENDING`=1, `CLEANUP_STATUS_DELETED`=2, `CLEANUP_STATUS_FAILED`=3 |
| `elwark.folio.admin.v1.DeviceKeyProtection` | `DEVICE_KEY_PROTECTION_UNSPECIFIED`=0, `DEVICE_KEY_PROTECTION_SECURE_ENCLAVE`=1, `DEVICE_KEY_PROTECTION_SOFTWARE`=2 |
| `elwark.folio.admin.v1.EffectiveFeatureSource` | `EFFECTIVE_FEATURE_SOURCE_UNSPECIFIED`=0, `EFFECTIVE_FEATURE_SOURCE_DEFAULT`=1, `EFFECTIVE_FEATURE_SOURCE_GROUP`=2, `EFFECTIVE_FEATURE_SOURCE_OVERRIDE`=3 |
| `elwark.folio.admin.v1.LicenseKind` | `LICENSE_KIND_UNSPECIFIED`=0, `LICENSE_KIND_PAID`=1, `LICENSE_KIND_GIFT`=2 |
| `elwark.folio.admin.v1.LicenseStatus` | `LICENSE_STATUS_UNSPECIFIED`=0, `LICENSE_STATUS_ACTIVE`=1, `LICENSE_STATUS_REVOKED`=2 |
| `elwark.folio.admin.v1.ReleaseStatus` | `RELEASE_STATUS_UNSPECIFIED`=0, `RELEASE_STATUS_PUBLISHED`=1, `RELEASE_STATUS_WITHDRAWN`=2 |
| `elwark.identity.accounts.v1.AccountState` | `ACCOUNT_STATE_UNSPECIFIED`=0, `ACCOUNT_STATE_ACTIVE`=1, `ACCOUNT_STATE_DISABLED`=2, `ACCOUNT_STATE_DELETED`=3 |
| `elwark.identity.events.v1.DeliveryAckOutcome` | `DELIVERY_ACK_OUTCOME_UNSPECIFIED`=0, `DELIVERY_ACK_OUTCOME_APPLIED`=1, `DELIVERY_ACK_OUTCOME_ALREADY_APPLIED`=2, `DELIVERY_ACK_OUTCOME_STALE_IGNORED`=3 |
| `elwark.identity.messaging.v1.MessageStatus` | `MESSAGE_STATUS_UNSPECIFIED`=0, `MESSAGE_STATUS_PENDING`=1, `MESSAGE_STATUS_SENT`=2, `MESSAGE_STATUS_NOT_FOUND`=3 |

Нулевые значения — `*_UNSPECIFIED`; получатель обязан терпеть неизвестные значения и не трактовать их как успех.
