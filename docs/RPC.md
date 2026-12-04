# Общий документ взаимодействия сервисов: gRPC

Каталог содержит 80 RPC. Поддерживайте его вручную в том же изменении, что и схемы `proto/`. Сверяйте методы и поля запросов и ответов с исходными схемами или с дескриптором Buf.

Сервисы используют приватный native gRPC/HTTP2 и машинную авторизацию. Транспорт Railway (TLS или h2c) подтверждается на O1. Сервисы сами проверяют авторизацию и владение ресурсами. Продуктовые ответы не раскрывают адреса доставки.

[Правила контрактов](../README.md) · [Семантика, лимиты и права](../CHANGELOG.md).

## elwark.billing.admin.v1.OperationsService

Source: [elwark/billing/admin/v1/operations_service.proto](../proto/elwark/billing/admin/v1/operations_service.proto)

### /elwark.billing.admin.v1.OperationsService/ListOffers

| Direction | Message | Fields (field number: name/type) |
| --- | --- | --- |
| Request | `ListOffersRequest` | 1: `page` (elwark.common.v1.PageRequest) |
| Response | `ListOffersResponse` | 1: `offers` (repeated elwark.billing.admin.v1.AdminOffer); 2: `has_more` (bool) |

### /elwark.billing.admin.v1.OperationsService/SetOffer

| Direction | Message | Fields (field number: name/type) |
| --- | --- | --- |
| Request | `SetOfferRequest` | 1: `mutation` (elwark.common.v1.MutationContext); 2: `offer` (elwark.billing.admin.v1.AdminOffer) |
| Response | `SetOfferResponse` | 1: `receipt` (elwark.common.v1.MutationReceipt) |

### /elwark.billing.admin.v1.OperationsService/DeleteOffer

| Direction | Message | Fields (field number: name/type) |
| --- | --- | --- |
| Request | `DeleteOfferRequest` | 1: `mutation` (elwark.common.v1.MutationContext); 2: `sku` (string) |
| Response | `DeleteOfferResponse` | 1: `receipt` (elwark.common.v1.MutationReceipt) |

### /elwark.billing.admin.v1.OperationsService/ListPrices

| Direction | Message | Fields (field number: name/type) |
| --- | --- | --- |
| Request | `ListPricesRequest` | 1: `page` (elwark.common.v1.PageRequest); 2: `sku` (optional string); 3: `provider_code` (optional string); 4: `provider_item` (optional string); 5: `active` (optional bool) |
| Response | `ListPricesResponse` | 1: `prices` (repeated elwark.billing.admin.v1.OfferPrice); 2: `has_more` (bool) |

### /elwark.billing.admin.v1.OperationsService/SetPrice

| Direction | Message | Fields (field number: name/type) |
| --- | --- | --- |
| Request | `SetPriceRequest` | 1: `mutation` (elwark.common.v1.MutationContext); 2: `price` (elwark.billing.admin.v1.OfferPrice) |
| Response | `SetPriceResponse` | 1: `receipt` (elwark.common.v1.MutationReceipt) |

### /elwark.billing.admin.v1.OperationsService/DeletePrice

| Direction | Message | Fields (field number: name/type) |
| --- | --- | --- |
| Request | `DeletePriceRequest` | 1: `mutation` (elwark.common.v1.MutationContext); 2: `price_id` (elwark.common.v1.ResourceId) |
| Response | `DeletePriceResponse` | 1: `receipt` (elwark.common.v1.MutationReceipt) |

### /elwark.billing.admin.v1.OperationsService/ListProviders

| Direction | Message | Fields (field number: name/type) |
| --- | --- | --- |
| Request | `ListProvidersRequest` | 1: `page` (elwark.common.v1.PageRequest) |
| Response | `ListProvidersResponse` | 1: `providers` (repeated elwark.billing.admin.v1.Provider); 2: `has_more` (bool) |

### /elwark.billing.admin.v1.OperationsService/SetProvider

| Direction | Message | Fields (field number: name/type) |
| --- | --- | --- |
| Request | `SetProviderRequest` | 1: `mutation` (elwark.common.v1.MutationContext); 2: `provider` (elwark.billing.admin.v1.Provider) |
| Response | `SetProviderResponse` | 1: `receipt` (elwark.common.v1.MutationReceipt) |

### /elwark.billing.admin.v1.OperationsService/ListOrders

| Direction | Message | Fields (field number: name/type) |
| --- | --- | --- |
| Request | `ListOrdersRequest` | 1: `page` (elwark.common.v1.PageRequest) |
| Response | `ListOrdersResponse` | 1: `orders` (repeated elwark.billing.admin.v1.Order); 2: `has_more` (bool) |

### /elwark.billing.admin.v1.OperationsService/GetOrder

| Direction | Message | Fields (field number: name/type) |
| --- | --- | --- |
| Request | `GetOrderRequest` | 1: `order_id` (elwark.common.v1.ResourceId) |
| Response | `GetOrderResponse` | 1: `order` (elwark.billing.admin.v1.Order) |

### /elwark.billing.admin.v1.OperationsService/ListPaymentEvents

| Direction | Message | Fields (field number: name/type) |
| --- | --- | --- |
| Request | `ListPaymentEventsRequest` | 1: `page` (elwark.common.v1.PageRequest); 2: `order_id` (elwark.common.v1.ResourceId) |
| Response | `ListPaymentEventsResponse` | 1: `events` (repeated elwark.billing.admin.v1.PaymentEvent); 2: `has_more` (bool) |

### /elwark.billing.admin.v1.OperationsService/RefundOrder

| Direction | Message | Fields (field number: name/type) |
| --- | --- | --- |
| Request | `RefundOrderRequest` | 1: `mutation` (elwark.common.v1.MutationContext); 2: `order_id` (elwark.common.v1.ResourceId) |
| Response | `RefundOrderResponse` | 1: `receipt` (elwark.common.v1.MutationReceipt) |

## elwark.billing.events.v1.BillingEventsService

Source: [elwark/billing/events/v1/billing_events_service.proto](../proto/elwark/billing/events/v1/billing_events_service.proto)

### /elwark.billing.events.v1.BillingEventsService/HandleBillingEvent

| Direction | Message | Fields (field number: name/type) |
| --- | --- | --- |
| Request | `HandleBillingEventRequest` | 3: `event_type` (string); 4: `occurred_at` (google.protobuf.Timestamp); 1: `completed` (elwark.billing.events.v1.PurchaseCompleted); 2: `reversed` (elwark.billing.events.v1.PurchaseReversed) |
| Response | `HandleBillingEventResponse` | 1: `event_id` (elwark.common.v1.ResourceId) |

## elwark.billing.v1.CheckoutService

Source: [elwark/billing/v1/checkout_service.proto](../proto/elwark/billing/v1/checkout_service.proto)

### /elwark.billing.v1.CheckoutService/ListOffers

| Direction | Message | Fields (field number: name/type) |
| --- | --- | --- |
| Request | `ListOffersRequest` | 1: `product` (string); 2: `country` (optional string); 3: `page` (elwark.common.v1.PageRequest) |
| Response | `ListOffersResponse` | 1: `offers` (repeated elwark.billing.v1.Offer); 2: `has_more` (bool) |

### /elwark.billing.v1.CheckoutService/CreateCheckout

| Direction | Message | Fields (field number: name/type) |
| --- | --- | --- |
| Request | `CreateCheckoutRequest` | 1: `account_id` (elwark.common.v1.AccountId); 2: `sku` (string); 3: `idempotency_key` (string); 4: `return_url` (string) |
| Response | `CreateCheckoutResponse` | 1: `checkout_id` (elwark.common.v1.ResourceId); 2: `url` (string); 3: `expires_at` (google.protobuf.Timestamp) |

### /elwark.billing.v1.CheckoutService/GetCheckout

| Direction | Message | Fields (field number: name/type) |
| --- | --- | --- |
| Request | `GetCheckoutRequest` | 1: `account_id` (elwark.common.v1.AccountId); 2: `checkout_id` (elwark.common.v1.ResourceId) |
| Response | `GetCheckoutResponse` | 1: `status` (elwark.billing.v1.CheckoutStatus); 2: `url` (optional string); 3: `expires_at` (google.protobuf.Timestamp) |

## elwark.billing.v1.ReceiptsService

Source: [elwark/billing/v1/receipts_service.proto](../proto/elwark/billing/v1/receipts_service.proto)

### /elwark.billing.v1.ReceiptsService/ListReceipts

| Direction | Message | Fields (field number: name/type) |
| --- | --- | --- |
| Request | `ListReceiptsRequest` | 1: `account_id` (elwark.common.v1.AccountId); 2: `page` (elwark.common.v1.PageRequest) |
| Response | `ListReceiptsResponse` | 1: `receipts` (repeated elwark.billing.v1.Receipt); 2: `has_more` (bool) |

### /elwark.billing.v1.ReceiptsService/GetReceipt

| Direction | Message | Fields (field number: name/type) |
| --- | --- | --- |
| Request | `GetReceiptRequest` | 1: `account_id` (elwark.common.v1.AccountId); 2: `receipt_id` (elwark.common.v1.ResourceId) |
| Response | `GetReceiptResponse` | 1: `receipt` (elwark.billing.v1.Receipt) |

## elwark.fit.admin.v1.OperationsService

Source: [elwark/fit/admin/v1/operations_service.proto](../proto/elwark/fit/admin/v1/operations_service.proto)

### /elwark.fit.admin.v1.OperationsService/ListConnections

| Direction | Message | Fields (field number: name/type) |
| --- | --- | --- |
| Request | `ListConnectionsRequest` | 1: `page` (elwark.common.v1.PageRequest); 2: `account_id` (optional elwark.common.v1.AccountId); 3: `provider_id` (optional string); 4: `state` (optional string) |
| Response | `ListConnectionsResponse` | 1: `items` (repeated elwark.fit.admin.v1.ConnectionStatus); 2: `total` (int64); 3: `page` (int32); 4: `page_size` (int32) |

### /elwark.fit.admin.v1.OperationsService/GetConnection

| Direction | Message | Fields (field number: name/type) |
| --- | --- | --- |
| Request | `GetConnectionRequest` | 1: `connection_id` (elwark.common.v1.ResourceId) |
| Response | `GetConnectionResponse` | 1: `connection` (elwark.fit.admin.v1.ConnectionStatus) |

### /elwark.fit.admin.v1.OperationsService/ListSyncJobs

| Direction | Message | Fields (field number: name/type) |
| --- | --- | --- |
| Request | `ListSyncJobsRequest` | 1: `page` (elwark.common.v1.PageRequest); 2: `connection_id` (optional elwark.common.v1.ResourceId); 3: `account_id` (optional elwark.common.v1.AccountId); 4: `status` (optional string); 5: `from` (elwark.common.v1.LocalDate); 6: `to` (elwark.common.v1.LocalDate) |
| Response | `ListSyncJobsResponse` | 1: `items` (repeated elwark.fit.admin.v1.SyncJobStatus); 2: `total` (int64); 3: `page` (int32); 4: `page_size` (int32) |

### /elwark.fit.admin.v1.OperationsService/GetSyncJob

| Direction | Message | Fields (field number: name/type) |
| --- | --- | --- |
| Request | `GetSyncJobRequest` | 1: `job_id` (elwark.common.v1.ResourceId) |
| Response | `GetSyncJobResponse` | 1: `job` (elwark.fit.admin.v1.SyncJobStatus) |

### /elwark.fit.admin.v1.OperationsService/RetrySyncJob

| Direction | Message | Fields (field number: name/type) |
| --- | --- | --- |
| Request | `RetrySyncJobRequest` | 1: `job_id` (elwark.common.v1.ResourceId); 2: `connection_revision` (int64); 3: `mutation` (elwark.common.v1.MutationContext) |
| Response | `RetrySyncJobResponse` | 1: `job` (elwark.fit.admin.v1.SyncJobStatus) |

### /elwark.fit.admin.v1.OperationsService/ListProviders

| Direction | Message | Fields (field number: name/type) |
| --- | --- | --- |
| Request | `ListProvidersRequest` | empty |
| Response | `ListProvidersResponse` | 1: `providers` (repeated elwark.fit.admin.v1.ProviderStatus) |

### /elwark.fit.admin.v1.OperationsService/GetProvider

| Direction | Message | Fields (field number: name/type) |
| --- | --- | --- |
| Request | `GetProviderRequest` | 1: `provider_id` (string) |
| Response | `GetProviderResponse` | 1: `provider` (elwark.fit.admin.v1.ProviderStatus) |

## elwark.folio.admin.v1.CatalogService

Source: [elwark/folio/admin/v1/catalog_service.proto](../proto/elwark/folio/admin/v1/catalog_service.proto)

### /elwark.folio.admin.v1.CatalogService/ListProducts

| Direction | Message | Fields (field number: name/type) |
| --- | --- | --- |
| Request | `ListProductsRequest` | 1: `page` (elwark.common.v1.PageRequest) |
| Response | `ListProductsResponse` | 1: `items` (repeated elwark.folio.admin.v1.Product); 2: `total` (int64); 3: `page` (int32); 4: `page_size` (int32) |

### /elwark.folio.admin.v1.CatalogService/GetProduct

| Direction | Message | Fields (field number: name/type) |
| --- | --- | --- |
| Request | `GetProductRequest` | 1: `product_id` (string) |
| Response | `GetProductResponse` | 1: `product` (elwark.folio.admin.v1.Product) |

### /elwark.folio.admin.v1.CatalogService/UpdateProduct

| Direction | Message | Fields (field number: name/type) |
| --- | --- | --- |
| Request | `UpdateProductRequest` | 1: `product_id` (string); 2: `patch` (elwark.folio.admin.v1.ProductPatch); 3: `fields` (google.protobuf.FieldMask); 4: `mutation` (elwark.common.v1.MutationContext) |
| Response | `UpdateProductResponse` | 1: `product` (elwark.folio.admin.v1.Product) |

## elwark.folio.admin.v1.FeatureFlagService

Source: [elwark/folio/admin/v1/feature_flag_service.proto](../proto/elwark/folio/admin/v1/feature_flag_service.proto)

### /elwark.folio.admin.v1.FeatureFlagService/ListFlags

| Direction | Message | Fields (field number: name/type) |
| --- | --- | --- |
| Request | `ListFlagsRequest` | 1: `page` (elwark.common.v1.PageRequest); 2: `product_id` (optional string) |
| Response | `ListFlagsResponse` | 1: `items` (repeated elwark.folio.admin.v1.FeatureFlag); 2: `total` (int64); 3: `page` (int32); 4: `page_size` (int32) |

### /elwark.folio.admin.v1.FeatureFlagService/GetFlag

| Direction | Message | Fields (field number: name/type) |
| --- | --- | --- |
| Request | `GetFlagRequest` | 1: `flag_id` (string) |
| Response | `GetFlagResponse` | 1: `flag` (elwark.folio.admin.v1.FeatureFlag) |

### /elwark.folio.admin.v1.FeatureFlagService/CreateFlag

| Direction | Message | Fields (field number: name/type) |
| --- | --- | --- |
| Request | `CreateFlagRequest` | 1: `flag_id` (string); 2: `product_id` (string); 3: `name` (string); 4: `minimum_version` (optional string); 5: `maximum_version` (optional string); 6: `channels` (repeated string); 7: `mutation` (elwark.common.v1.MutationContext) |
| Response | `CreateFlagResponse` | 1: `flag` (elwark.folio.admin.v1.FeatureFlag) |

### /elwark.folio.admin.v1.FeatureFlagService/UpdateFlag

| Direction | Message | Fields (field number: name/type) |
| --- | --- | --- |
| Request | `UpdateFlagRequest` | 1: `flag_id` (string); 2: `patch` (elwark.folio.admin.v1.FeatureFlagPatch); 3: `fields` (google.protobuf.FieldMask); 4: `mutation` (elwark.common.v1.MutationContext) |
| Response | `UpdateFlagResponse` | 1: `flag` (elwark.folio.admin.v1.FeatureFlag) |

### /elwark.folio.admin.v1.FeatureFlagService/DeleteFlag

| Direction | Message | Fields (field number: name/type) |
| --- | --- | --- |
| Request | `DeleteFlagRequest` | 1: `flag_id` (string); 2: `mutation` (elwark.common.v1.MutationContext) |
| Response | `DeleteFlagResponse` | 1: `receipt` (elwark.common.v1.MutationReceipt) |

## elwark.folio.admin.v1.LicenseGroupService

Source: [elwark/folio/admin/v1/license_group_service.proto](../proto/elwark/folio/admin/v1/license_group_service.proto)

### /elwark.folio.admin.v1.LicenseGroupService/ListGroups

| Direction | Message | Fields (field number: name/type) |
| --- | --- | --- |
| Request | `ListGroupsRequest` | 1: `page` (elwark.common.v1.PageRequest); 2: `product_id` (optional string) |
| Response | `ListGroupsResponse` | 1: `items` (repeated elwark.folio.admin.v1.LicenseGroup); 2: `total` (int64); 3: `page` (int32); 4: `page_size` (int32) |

### /elwark.folio.admin.v1.LicenseGroupService/GetGroup

| Direction | Message | Fields (field number: name/type) |
| --- | --- | --- |
| Request | `GetGroupRequest` | 1: `group_id` (elwark.common.v1.ResourceId) |
| Response | `GetGroupResponse` | 1: `group` (elwark.folio.admin.v1.LicenseGroup) |

### /elwark.folio.admin.v1.LicenseGroupService/CreateGroup

| Direction | Message | Fields (field number: name/type) |
| --- | --- | --- |
| Request | `CreateGroupRequest` | 1: `product_id` (string); 2: `name` (string); 3: `mutation` (elwark.common.v1.MutationContext) |
| Response | `CreateGroupResponse` | 1: `group` (elwark.folio.admin.v1.LicenseGroup) |

### /elwark.folio.admin.v1.LicenseGroupService/UpdateGroup

| Direction | Message | Fields (field number: name/type) |
| --- | --- | --- |
| Request | `UpdateGroupRequest` | 1: `group_id` (elwark.common.v1.ResourceId); 2: `name` (string); 3: `rules` (repeated elwark.folio.admin.v1.GroupRule); 4: `fields` (google.protobuf.FieldMask); 5: `mutation` (elwark.common.v1.MutationContext) |
| Response | `UpdateGroupResponse` | 1: `group` (elwark.folio.admin.v1.LicenseGroup) |

### /elwark.folio.admin.v1.LicenseGroupService/DeleteGroup

| Direction | Message | Fields (field number: name/type) |
| --- | --- | --- |
| Request | `DeleteGroupRequest` | 1: `group_id` (elwark.common.v1.ResourceId); 2: `mutation` (elwark.common.v1.MutationContext) |
| Response | `DeleteGroupResponse` | 1: `receipt` (elwark.common.v1.MutationReceipt) |

## elwark.folio.admin.v1.LicenseService

Source: [elwark/folio/admin/v1/license_service.proto](../proto/elwark/folio/admin/v1/license_service.proto)

### /elwark.folio.admin.v1.LicenseService/ListLicenses

| Direction | Message | Fields (field number: name/type) |
| --- | --- | --- |
| Request | `ListLicensesRequest` | 1: `page` (elwark.common.v1.PageRequest); 2: `status` (optional elwark.folio.admin.v1.LicenseStatus); 3: `kind` (optional elwark.folio.admin.v1.LicenseKind); 4: `account_id` (optional elwark.common.v1.AccountId) |
| Response | `ListLicensesResponse` | 1: `items` (repeated elwark.folio.admin.v1.LicenseSummary); 2: `total` (int64); 3: `page` (int32); 4: `page_size` (int32) |

### /elwark.folio.admin.v1.LicenseService/GetLicense

| Direction | Message | Fields (field number: name/type) |
| --- | --- | --- |
| Request | `GetLicenseRequest` | 1: `license_id` (elwark.common.v1.ResourceId) |
| Response | `GetLicenseResponse` | 1: `license` (elwark.folio.admin.v1.LicenseDetails) |

### /elwark.folio.admin.v1.LicenseService/IssueGift

| Direction | Message | Fields (field number: name/type) |
| --- | --- | --- |
| Request | `IssueGiftRequest` | 1: `recipient_account_id` (elwark.common.v1.AccountId); 2: `product_id` (string); 3: `major_version` (int32); 4: `seats` (optional int32); 5: `mutation` (elwark.common.v1.MutationContext) |
| Response | `IssueGiftResponse` | 1: `license` (elwark.folio.admin.v1.LicenseSummary) |

### /elwark.folio.admin.v1.LicenseService/RevokeLicense

| Direction | Message | Fields (field number: name/type) |
| --- | --- | --- |
| Request | `RevokeLicenseRequest` | 1: `license_id` (elwark.common.v1.ResourceId); 2: `mutation` (elwark.common.v1.MutationContext) |
| Response | `RevokeLicenseResponse` | 1: `license` (elwark.folio.admin.v1.LicenseSummary) |

### /elwark.folio.admin.v1.LicenseService/AssignLicenseGroup

| Direction | Message | Fields (field number: name/type) |
| --- | --- | --- |
| Request | `AssignLicenseGroupRequest` | 1: `license_id` (elwark.common.v1.ResourceId); 2: `group_id` (elwark.common.v1.ResourceId); 3: `mutation` (elwark.common.v1.MutationContext) |
| Response | `AssignLicenseGroupResponse` | 1: `license` (elwark.folio.admin.v1.LicenseSummary) |

### /elwark.folio.admin.v1.LicenseService/ListFeatureOverrides

| Direction | Message | Fields (field number: name/type) |
| --- | --- | --- |
| Request | `ListFeatureOverridesRequest` | 1: `license_id` (elwark.common.v1.ResourceId); 2: `page` (elwark.common.v1.PageRequest) |
| Response | `ListFeatureOverridesResponse` | 1: `items` (repeated elwark.folio.admin.v1.FeatureOverride); 2: `total` (int64); 3: `page` (int32); 4: `page_size` (int32) |

### /elwark.folio.admin.v1.LicenseService/SetFeatureOverride

| Direction | Message | Fields (field number: name/type) |
| --- | --- | --- |
| Request | `SetFeatureOverrideRequest` | 1: `license_id` (elwark.common.v1.ResourceId); 2: `override` (elwark.folio.admin.v1.FeatureOverride); 3: `mutation` (elwark.common.v1.MutationContext) |
| Response | `SetFeatureOverrideResponse` | 1: `override` (elwark.folio.admin.v1.FeatureOverride) |

### /elwark.folio.admin.v1.LicenseService/ClearFeatureOverride

| Direction | Message | Fields (field number: name/type) |
| --- | --- | --- |
| Request | `ClearFeatureOverrideRequest` | 1: `license_id` (elwark.common.v1.ResourceId); 2: `flag_id` (string); 3: `mutation` (elwark.common.v1.MutationContext) |
| Response | `ClearFeatureOverrideResponse` | 1: `receipt` (elwark.common.v1.MutationReceipt) |

### /elwark.folio.admin.v1.LicenseService/PreviewFeatureAccess

| Direction | Message | Fields (field number: name/type) |
| --- | --- | --- |
| Request | `PreviewFeatureAccessRequest` | 1: `license_id` (elwark.common.v1.ResourceId); 2: `version` (string); 3: `channel` (optional string) |
| Response | `PreviewFeatureAccessResponse` | 1: `effective_features` (repeated elwark.folio.admin.v1.EffectiveFeature) |

### /elwark.folio.admin.v1.LicenseService/ListLicenseDevices

| Direction | Message | Fields (field number: name/type) |
| --- | --- | --- |
| Request | `ListLicenseDevicesRequest` | 1: `license_id` (elwark.common.v1.ResourceId); 2: `page` (elwark.common.v1.PageRequest) |
| Response | `ListLicenseDevicesResponse` | 1: `items` (repeated elwark.folio.admin.v1.LicenseDeviceSummary); 2: `total` (int64); 3: `page` (int32); 4: `page_size` (int32) |

## elwark.folio.admin.v1.OverviewService

Source: [elwark/folio/admin/v1/overview_service.proto](../proto/elwark/folio/admin/v1/overview_service.proto)

### /elwark.folio.admin.v1.OverviewService/GetOverview

| Direction | Message | Fields (field number: name/type) |
| --- | --- | --- |
| Request | `GetOverviewRequest` | 1: `from` (elwark.common.v1.LocalDate); 2: `to` (elwark.common.v1.LocalDate) |
| Response | `GetOverviewResponse` | 1: `active_licenses` (int64); 2: `active_devices` (int64); 3: `service_state` (string); 4: `version_stats` (repeated elwark.folio.admin.v1.VersionStat) |

## elwark.folio.admin.v1.ReleaseService

Source: [elwark/folio/admin/v1/release_service.proto](../proto/elwark/folio/admin/v1/release_service.proto)

### /elwark.folio.admin.v1.ReleaseService/ListReleases

| Direction | Message | Fields (field number: name/type) |
| --- | --- | --- |
| Request | `ListReleasesRequest` | 1: `page` (elwark.common.v1.PageRequest); 2: `product_id` (optional string); 3: `channel` (optional string); 4: `status` (optional elwark.folio.admin.v1.ReleaseStatus) |
| Response | `ListReleasesResponse` | 1: `items` (repeated elwark.folio.admin.v1.ReleaseSummary); 2: `total` (int64); 3: `page` (int32); 4: `page_size` (int32) |

### /elwark.folio.admin.v1.ReleaseService/GetRelease

| Direction | Message | Fields (field number: name/type) |
| --- | --- | --- |
| Request | `GetReleaseRequest` | 1: `release_id` (elwark.common.v1.ResourceId) |
| Response | `GetReleaseResponse` | 1: `release` (elwark.folio.admin.v1.ReleaseDetails) |

### /elwark.folio.admin.v1.ReleaseService/ListArtifacts

| Direction | Message | Fields (field number: name/type) |
| --- | --- | --- |
| Request | `ListArtifactsRequest` | 1: `page` (elwark.common.v1.PageRequest); 2: `release_id` (optional elwark.common.v1.ResourceId) |
| Response | `ListArtifactsResponse` | 1: `items` (repeated elwark.folio.admin.v1.ArtifactSummary); 2: `total` (int64); 3: `page` (int32); 4: `page_size` (int32) |

### /elwark.folio.admin.v1.ReleaseService/ListStorageCleanup

| Direction | Message | Fields (field number: name/type) |
| --- | --- | --- |
| Request | `ListStorageCleanupRequest` | 1: `page` (elwark.common.v1.PageRequest); 2: `status` (optional elwark.folio.admin.v1.CleanupStatus) |
| Response | `ListStorageCleanupResponse` | 1: `items` (repeated elwark.folio.admin.v1.CleanupSummary); 2: `total` (int64); 3: `page` (int32); 4: `page_size` (int32) |

## elwark.identity.accounts.v1.AccountReadService

Source: [elwark/identity/accounts/v1/account_read_service.proto](../proto/elwark/identity/accounts/v1/account_read_service.proto)

### /elwark.identity.accounts.v1.AccountReadService/GetAccount

| Direction | Message | Fields (field number: name/type) |
| --- | --- | --- |
| Request | `GetAccountRequest` | 1: `account_id` (elwark.common.v1.AccountId) |
| Response | `GetAccountResponse` | 1: `account` (elwark.identity.accounts.v1.AccountSummary) |

### /elwark.identity.accounts.v1.AccountReadService/BatchGetAccounts

| Direction | Message | Fields (field number: name/type) |
| --- | --- | --- |
| Request | `BatchGetAccountsRequest` | 1: `account_ids` (repeated elwark.common.v1.AccountId) |
| Response | `BatchGetAccountsResponse` | 1: `results` (repeated elwark.identity.accounts.v1.AccountLookupResult) |

### /elwark.identity.accounts.v1.AccountReadService/GetAccountState

| Direction | Message | Fields (field number: name/type) |
| --- | --- | --- |
| Request | `GetAccountStateRequest` | 1: `account_id` (elwark.common.v1.AccountId) |
| Response | `GetAccountStateResponse` | 1: `state` (elwark.identity.accounts.v1.AccountDeliveryState) |

## elwark.identity.admin.v1.AccountAdminService

Source: [elwark/identity/admin/v1/account_admin_service.proto](../proto/elwark/identity/admin/v1/account_admin_service.proto)

### /elwark.identity.admin.v1.AccountAdminService/ListAccounts

| Direction | Message | Fields (field number: name/type) |
| --- | --- | --- |
| Request | `ListAccountsRequest` | 1: `page` (elwark.common.v1.PageRequest); 2: `state` (optional string) |
| Response | `ListAccountsResponse` | 1: `items` (repeated elwark.identity.admin.v1.AdminAccount); 2: `total` (int64); 3: `page` (int32); 4: `page_size` (int32) |

### /elwark.identity.admin.v1.AccountAdminService/GetAccount

| Direction | Message | Fields (field number: name/type) |
| --- | --- | --- |
| Request | `GetAccountRequest` | 1: `account_id` (elwark.common.v1.AccountId) |
| Response | `GetAccountResponse` | 1: `account` (elwark.identity.admin.v1.AdminAccount) |

### /elwark.identity.admin.v1.AccountAdminService/UpdateAccount

| Direction | Message | Fields (field number: name/type) |
| --- | --- | --- |
| Request | `UpdateAccountRequest` | 1: `account_id` (elwark.common.v1.AccountId); 2: `patch` (elwark.identity.admin.v1.AccountProfilePatch); 3: `fields` (google.protobuf.FieldMask); 4: `mutation` (elwark.common.v1.MutationContext) |
| Response | `UpdateAccountResponse` | 1: `account` (elwark.identity.admin.v1.AdminAccount) |

### /elwark.identity.admin.v1.AccountAdminService/BlockAccount

| Direction | Message | Fields (field number: name/type) |
| --- | --- | --- |
| Request | `BlockAccountRequest` | 1: `account_id` (elwark.common.v1.AccountId); 3: `mutation` (elwark.common.v1.MutationContext) |
| Response | `BlockAccountResponse` | 1: `account` (elwark.identity.admin.v1.AdminAccount) |

### /elwark.identity.admin.v1.AccountAdminService/UnblockAccount

| Direction | Message | Fields (field number: name/type) |
| --- | --- | --- |
| Request | `UnblockAccountRequest` | 1: `account_id` (elwark.common.v1.AccountId); 2: `mutation` (elwark.common.v1.MutationContext) |
| Response | `UnblockAccountResponse` | 1: `account` (elwark.identity.admin.v1.AdminAccount) |

### /elwark.identity.admin.v1.AccountAdminService/DeleteAccount

| Direction | Message | Fields (field number: name/type) |
| --- | --- | --- |
| Request | `DeleteAccountRequest` | 1: `account_id` (elwark.common.v1.AccountId); 2: `mutation` (elwark.common.v1.MutationContext) |
| Response | `DeleteAccountResponse` | 1: `receipt` (elwark.common.v1.MutationReceipt) |

### /elwark.identity.admin.v1.AccountAdminService/ListExternalIdentities

| Direction | Message | Fields (field number: name/type) |
| --- | --- | --- |
| Request | `ListExternalIdentitiesRequest` | 1: `account_id` (elwark.common.v1.AccountId); 2: `page` (elwark.common.v1.PageRequest) |
| Response | `ListExternalIdentitiesResponse` | 1: `items` (repeated elwark.identity.admin.v1.ExternalIdentitySummary); 2: `total` (int64); 3: `page` (int32); 4: `page_size` (int32) |

### /elwark.identity.admin.v1.AccountAdminService/UnlinkExternalIdentity

| Direction | Message | Fields (field number: name/type) |
| --- | --- | --- |
| Request | `UnlinkExternalIdentityRequest` | 1: `account_id` (elwark.common.v1.AccountId); 2: `identity_id` (elwark.common.v1.ResourceId); 3: `mutation` (elwark.common.v1.MutationContext) |
| Response | `UnlinkExternalIdentityResponse` | 1: `receipt` (elwark.common.v1.MutationReceipt) |

### /elwark.identity.admin.v1.AccountAdminService/GetAccountRoles

| Direction | Message | Fields (field number: name/type) |
| --- | --- | --- |
| Request | `GetAccountRolesRequest` | 1: `account_id` (elwark.common.v1.AccountId) |
| Response | `GetAccountRolesResponse` | 1: `roles` (elwark.identity.admin.v1.AccountRoles) |

### /elwark.identity.admin.v1.AccountAdminService/ReplaceAccountRoles

| Direction | Message | Fields (field number: name/type) |
| --- | --- | --- |
| Request | `ReplaceAccountRolesRequest` | 1: `account_id` (elwark.common.v1.AccountId); 2: `roles` (repeated string); 3: `mutation` (elwark.common.v1.MutationContext) |
| Response | `ReplaceAccountRolesResponse` | 1: `roles` (elwark.identity.admin.v1.AccountRoles) |

## elwark.identity.admin.v1.ContactAdminService

Source: [elwark/identity/admin/v1/contact_admin_service.proto](../proto/elwark/identity/admin/v1/contact_admin_service.proto)

### /elwark.identity.admin.v1.ContactAdminService/ListContactPoints

| Direction | Message | Fields (field number: name/type) |
| --- | --- | --- |
| Request | `ListContactPointsRequest` | 1: `account_id` (elwark.common.v1.AccountId); 2: `page` (elwark.common.v1.PageRequest) |
| Response | `ListContactPointsResponse` | 1: `items` (repeated elwark.identity.admin.v1.ContactPoint); 2: `total` (int64); 3: `page` (int32); 4: `page_size` (int32) |

## elwark.identity.admin.v1.MessageAdminService

Source: [elwark/identity/admin/v1/message_admin_service.proto](../proto/elwark/identity/admin/v1/message_admin_service.proto)

### /elwark.identity.admin.v1.MessageAdminService/ListMessageRequests

| Direction | Message | Fields (field number: name/type) |
| --- | --- | --- |
| Request | `ListMessageRequestsRequest` | 1: `page` (elwark.common.v1.PageRequest); 2: `application_id` (optional string); 3: `account_id` (optional elwark.common.v1.AccountId); 4: `status` (optional elwark.identity.messaging.v1.MessageStatus) |
| Response | `ListMessageRequestsResponse` | 1: `items` (repeated elwark.identity.admin.v1.MessageRequestSummary); 2: `total` (int64); 3: `page` (int32); 4: `page_size` (int32) |

### /elwark.identity.admin.v1.MessageAdminService/GetMessageRequest

| Direction | Message | Fields (field number: name/type) |
| --- | --- | --- |
| Request | `GetMessageRequestRequest` | 1: `message_id` (elwark.common.v1.ResourceId) |
| Response | `GetMessageRequestResponse` | 1: `message` (elwark.identity.admin.v1.MessageRequestSummary) |

## elwark.identity.admin.v1.IdentityOperationsService

Source: [elwark/identity/admin/v1/operations_service.proto](../proto/elwark/identity/admin/v1/operations_service.proto)

### /elwark.identity.admin.v1.IdentityOperationsService/ListWorkers

| Direction | Message | Fields (field number: name/type) |
| --- | --- | --- |
| Request | `ListWorkersRequest` | empty |
| Response | `ListWorkersResponse` | 1: `workers` (repeated elwark.identity.admin.v1.WorkerSummary) |

### /elwark.identity.admin.v1.IdentityOperationsService/GetMessageQueueOverview

| Direction | Message | Fields (field number: name/type) |
| --- | --- | --- |
| Request | `GetMessageQueueOverviewRequest` | empty |
| Response | `GetMessageQueueOverviewResponse` | 1: `queued` (int64); 2: `retrying` (int64); 3: `oldest_due_age_seconds` (optional int64) |

### /elwark.identity.admin.v1.IdentityOperationsService/ListClients

| Direction | Message | Fields (field number: name/type) |
| --- | --- | --- |
| Request | `ListClientsRequest` | 1: `page` (elwark.common.v1.PageRequest) |
| Response | `ListClientsResponse` | 1: `items` (repeated elwark.identity.admin.v1.ClientSummary); 2: `total` (int64); 3: `page` (int32); 4: `page_size` (int32) |

### /elwark.identity.admin.v1.IdentityOperationsService/GetClient

| Direction | Message | Fields (field number: name/type) |
| --- | --- | --- |
| Request | `GetClientRequest` | 1: `client_id` (string) |
| Response | `GetClientResponse` | 1: `client` (elwark.identity.admin.v1.ClientSummary) |

## elwark.identity.admin.v1.SessionAdminService

Source: [elwark/identity/admin/v1/session_admin_service.proto](../proto/elwark/identity/admin/v1/session_admin_service.proto)

### /elwark.identity.admin.v1.SessionAdminService/RevokeAccountSessions

| Direction | Message | Fields (field number: name/type) |
| --- | --- | --- |
| Request | `RevokeAccountSessionsRequest` | 1: `account_id` (elwark.common.v1.AccountId); 2: `mutation` (elwark.common.v1.MutationContext) |
| Response | `RevokeAccountSessionsResponse` | 1: `receipt` (elwark.common.v1.MutationReceipt) |

### /elwark.identity.admin.v1.SessionAdminService/ListPasskeys

| Direction | Message | Fields (field number: name/type) |
| --- | --- | --- |
| Request | `ListPasskeysRequest` | 1: `account_id` (elwark.common.v1.AccountId); 2: `page` (elwark.common.v1.PageRequest) |
| Response | `ListPasskeysResponse` | 1: `items` (repeated elwark.identity.admin.v1.PasskeySummary); 2: `total` (int64); 3: `page` (int32); 4: `page_size` (int32) |

### /elwark.identity.admin.v1.SessionAdminService/RevokePasskey

| Direction | Message | Fields (field number: name/type) |
| --- | --- | --- |
| Request | `RevokePasskeyRequest` | 1: `account_id` (elwark.common.v1.AccountId); 2: `credential_id` (elwark.common.v1.ResourceId); 3: `mutation` (elwark.common.v1.MutationContext) |
| Response | `RevokePasskeyResponse` | 1: `receipt` (elwark.common.v1.MutationReceipt) |

## elwark.identity.events.v1.AccountEventsReceiverService

Source: [elwark/identity/events/v1/account_events_receiver_service.proto](../proto/elwark/identity/events/v1/account_events_receiver_service.proto)

### /elwark.identity.events.v1.AccountEventsReceiverService/DeliverAccountEvent

| Direction | Message | Fields (field number: name/type) |
| --- | --- | --- |
| Request | `DeliverAccountEventRequest` | 1: `event` (elwark.identity.events.v1.AccountEvent) |
| Response | `DeliverAccountEventResponse` | 1: `event_id` (string); 2: `outcome` (elwark.identity.events.v1.DeliveryAckOutcome) |

## elwark.identity.messaging.v1.MessagingService

Source: [elwark/identity/messaging/v1/messaging_service.proto](../proto/elwark/identity/messaging/v1/messaging_service.proto)

### /elwark.identity.messaging.v1.MessagingService/EnqueueMessage

| Direction | Message | Fields (field number: name/type) |
| --- | --- | --- |
| Request | `EnqueueMessageRequest` | 1: `account_id` (elwark.common.v1.AccountId); 2: `idempotency_key` (string); 3: `scheduled_at` (google.protobuf.Timestamp); 10: `email` (elwark.identity.messaging.v1.EmailContent) |
| Response | `EnqueueMessageResponse` | 1: `message_id` (elwark.common.v1.ResourceId); 2: `status` (elwark.identity.messaging.v1.MessageStatus); 3: `accepted_at` (google.protobuf.Timestamp); 4: `replayed` (bool) |

### /elwark.identity.messaging.v1.MessagingService/GetMessageStatus

| Direction | Message | Fields (field number: name/type) |
| --- | --- | --- |
| Request | `GetMessageStatusRequest` | 1: `message_id` (elwark.common.v1.ResourceId) |
| Response | `GetMessageStatusResponse` | 1: `message_id` (elwark.common.v1.ResourceId); 2: `status` (elwark.identity.messaging.v1.MessageStatus); 3: `processed_at` (google.protobuf.Timestamp) |

## elwark.identity.security.v1.StaffAuthorizationService

Source: [elwark/identity/security/v1/staff_authorization_service.proto](../proto/elwark/identity/security/v1/staff_authorization_service.proto)

### /elwark.identity.security.v1.StaffAuthorizationService/GetAccessContext

| Direction | Message | Fields (field number: name/type) |
| --- | --- | --- |
| Request | `GetAccessContextRequest` | empty |
| Response | `GetAccessContextResponse` | 1: `admitted` (bool); 2: `account_id` (elwark.common.v1.AccountId); 3: `staff_session_id` (elwark.common.v1.ResourceId); 4: `user_verified` (bool); 5: `user_verified_at` (google.protobuf.Timestamp); 6: `session_expires_at` (google.protobuf.Timestamp); 7: `decided_at` (google.protobuf.Timestamp); 8: `error_code` (optional string) |

Total RPC methods: 80.
