# Changelog

## 1.0.0 — рабочий draft, ещё не выпущено

- Notification application удалён; репозиторий содержит только protocol source, документацию и tooling проверки.
- Native gRPC schemas Identity, Folio и fit.
- AccountId-based MessagingService с отдельными понятиями контакта, канала и transport provider; email — первый канал.
- Safe errors, idempotent mutations, account events, staff authorization, product delivery authorization.
- Pinned submodule workflow, breaking check и .NET/Rust smoke.

27 proto/94 RPC находятся в неопубликованном рабочем diff. Нет опубликованного contract baseline/tag, готовность runtime servers этим набором не подтверждается. Исходный Notification доступен в Git history до замены.

Текущий .NET smoke/toolchain target10 — legacy baseline. Обязательное обновление на net11.0/SDK11.0.100 и повторная проверка .NET11↔Rust smoke/CI входят в K1/M01; документационная правка их не выполняет. [Решение владельца от 30 ноября 2026 года](docs/USER-DATA-CONTRACT-GAPS.md) передаёт локальные Account/profile/access/bans/permissions каждому продукту; Id локального Account равен IdentityAccountId. Membership-change events и lifecycle/admin polling исключены из целевого backlog. Identity надёжно публикует AccountDeleted, приложения независимо обрабатывают последствия; технические retry/ACK не означают global purge completion. Текущий draft всё ещё содержит GetApplicationMembership/MembershipAdminService и требует отдельной будущей сверки/удаления или корректировки schemas; в этой документационной сессии 27 proto/94 RPC не изменены. Staff read-context остаётся ограниченным будущим дополнением для Identity staff admission, без продуктовых permissions. Архивы личных данных и функции приложения для создания, ротации и восстановления копий БД не входят в release/backlog; фотоэкспорт Folio и облачное обслуживание копий БД не затронуты.
