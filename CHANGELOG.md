# Changelog

## 1.0.0 — закоммичено и запушено, тег не опубликован

- Notification application удалён; репозиторий содержит только protocol source, документацию и tooling проверки.
- Native gRPC schemas Identity, Folio и Fit.
- AccountId-based MessagingService с отдельными понятиями контакта, канала и transport provider; email — первый канал.
- Safe errors, idempotent mutations, account events, staff authorization, product delivery authorization.
- Pinned submodule workflow, breaking check и .NET/Rust smoke.

27 proto / 94 RPC закоммичены и запушены; тегов и опубликованного baseline нет, готовность runtime servers этим набором не подтверждается. Каталога notification в дереве нет, его история сохранена в Git. Правки §4.1 общего файла, proto Billing, net11.0 и тег — [MIGRATION](docs/MIGRATION.md), задачи K1.1–K1.5.

Текущий .NET smoke/toolchain target10 — legacy baseline. Обязательное обновление на net11.0/SDK 11.0.100 и повторная проверка .NET 11 ↔ Rust smoke/CI — задача K1.2. [Решение владельца от 30 ноября 2026 года](docs/USER-DATA-CONTRACT-GAPS.md) передаёт локальные Account/profile/access/bans/permissions каждому продукту; Id локального Account равен IdentityAccountId. Membership-change events и lifecycle/admin polling исключены из целевого backlog. Identity надёжно публикует AccountDeleted, приложения независимо обрабатывают последствия; технические retry/ACK не означают global purge completion. Текущий draft всё ещё содержит GetApplicationMembership/MembershipAdminService и требует отдельной будущей сверки/удаления или корректировки schemas; удаление — задача K1.1. Staff read-context остаётся ограниченным будущим дополнением для Identity staff admission, без продуктовых permissions. Архивы личных данных и функции приложения для создания, ротации и восстановления копий БД не входят в release/backlog; фотоэкспорт Folio и облачное обслуживание копий БД не затронуты.
