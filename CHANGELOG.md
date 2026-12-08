# Журнал изменений Contracts

Записи описывают семантику изменений схем: пределы, отображение прав, сроки и ошибки. Поля и номера — в [proto](proto/elwark).
Политика v1: изменения вносятся в текущий `.v1` на месте, совместимость со старыми версиями не требуется.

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
