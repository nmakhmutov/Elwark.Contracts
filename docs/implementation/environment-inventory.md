# K0/O0. Окружение Contracts

Реестр M00 фиксирует исходный снимок выпуска и подключения схем на 2026-12-04. Действующий workflow и политика v1 описаны в [плане Contracts](../MIGRATION.md#k12-минимальная-проверка-схем-bufyaml-и-ci-formatlintbuild). Contracts публикует схемы через Git. Среды выполнения и их настройки инвентаризируют владельцы соответствующих сервисов.

| Где | Настройка | Для чего |
| --- | --- | --- |
| [GitHub Actions](../../.github/workflows/contracts.yml) | `pull_request`, push в `master`/`main`, `workflow_dispatch` | Задание `schemas` проверяет согласованный commit. |
| [GitHub Actions](../../.github/workflows/contracts.yml) | `permissions.contents: read`, `fetch-depth: 0`, `github.token` | Исходный снимок предусматривал выбор release tag; текущий workflow использует встроенный токен GitHub без выбора тега для breaking. |
| Локальная проверка и CI | Buf 1.75.0, [buf.yaml](../../buf.yaml) | Ранее CI выполнял `format`, `lint` и условный `breaking`; сейчас CI и локальная проверка выполняют `format`, `lint`, `build`. Тег не включает breaking автоматически. |
| [Репозитории потребителей](../MIGRATION.md#k2-подключение-потребителей-m01-затем-по-этапам) | Read-only доступ к `contracts/` | CI проверяет чистый закреплённый gitlink, сборку и поведение потребителя. |

Доступ к приватному репозиторию и защиту тегов подтверждает владелец. Приватный HTTP/2 в Railway, живой вход, доставка, внешние поставщики и правила staging относятся к [внешним условиям миграции](../../../ELWARK-MIGRATION.md#6-внешние-условия). Статус выпуска и подтверждённый запуск CI приведены в [плане Contracts](../MIGRATION.md).
