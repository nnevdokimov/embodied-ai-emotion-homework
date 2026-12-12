# Class 05 seminar: metaphor coherence

## Расчёты и выводы

Шаги 4–6 семинара выполнены для трёх исходных метафор и двух контрольных вариантов: ошибочного отображения ролей и буквального контекста.

- [Результаты и веса в Excel](outputs/seminar_results/Metaphor_scores.xlsx): P, Cov, NC, H, два baseline, три набора весов и проверка рёбер.
- [Краткий отчёт и фраза для выступления](REPORT.md).
- [Скрипт расчёта](score_metaphors.py): `python3 score_metaphors.py`; данные кейсов — `cases.json`, настройки — `weights.csv`, результаты — `results/`.

Жёлтые ячейки Excel позволяют менять веса. При изменении входных графов нужно заново запустить скрипт; числители в Excel — сохранённый результат его расчёта.

## Исходные графы и соответствия

По слайдам 34–36 Class 05: два основных примера (EXP_01, EXP_05) и один запасной (EXP_18). В каждой паре source — физическая область-источник метафоры, target — эмоциональная ситуация.

Существующие ID понятий и схем сохранены. Связи `evokes`, `structured_by` и выбранные `co_activates_with` перенесены из `HA3_Emotion/edges.csv`. Новые связи отмечены `seminar_extension` и относятся только к указанному предложению. Полный граф HA3 сохраняет остальные связи.

В CSV одна строка — одна направленная типизированная связь. Узлы — уникальные значения `source` и `target`; подписи даны в `source_label` и `target_label`. `evidence` содержит слова из исходной фразы, `rationale` — обоснование. Физические ситуации реконструированы для анализа метафор, а не взяты из отдельного корпуса.

`scope=selected` отмечает отношения ситуации и задаёт знаменатели скоринга. `schema_anchor` и `annotation_anchor` связывают их с прошлой работой и не являются переносом между физической и эмоциональной областями. Исходный выбор scope сохранён при расчёте.

`mapping.csv` задаёт частичные соответствия ролей, а не тождество понятий. Уверенность: 1 — предположение, 2 — правдоподобно, 3 — явно поддержано контекстом. В `annotator` сохранён ID команды `team_emotion` из HA3.

## EXP_01: Bottled emotions

> She kept her emotions bottled up inside throughout the meeting.

Выражение: **kept her emotions bottled up inside**. Контекст: **throughout the meeting**.

Source domain: Sealed bottle with liquid. Target domain: Suppression of emotional expression.

Предполагаемый вывод: Her emotions remain unexpressed during the meeting.

Source: **6 узлов, 6 связей**. Target: **7 узлов, 8 связей**.

[Графы: PNG](01_bottled_emotions/graphs.png) · [SVG](01_bottled_emotions/graphs.svg) · [source_graph.csv](01_bottled_emotions/source_graph.csv) · [target_graph.csv](01_bottled_emotions/target_graph.csv) · [mapping.csv](01_bottled_emotions/mapping.csv)

| Source | Target | Соответствие | Уверенность |
| --- | --- | --- | --- |
| bottle | the woman | Ёмкость соответствует человеку, который удерживает чувства внутри. | 3 |
| liquid | emotion | Содержимое соответствует эмоциям. | 3 |
| stopper | emotional restraint | Закупоривание соответствует сдерживанию. | 3 |
| release of liquid | outward emotional expression | Выход жидкости соответствует выражению чувств. | 3 |

Сдерживание блокирует выражение чувств. Выражение здесь — возможное действие, которое подавляется, а не событие, которое произошло. Стекло, цвет и объём бутылки не переносятся.

## EXP_05: Anger boiled over

> His anger boiled over when the committee ignored his warning.

Выражение: **anger boiled over**. Контекст: **when the committee ignored his warning**.

Source domain: Boiling liquid overflowing a vessel. Target domain: Anger exceeding restraint.

Предполагаемый вывод: His anger breaks through restraint when the warning is ignored.

Source: **6 узлов, 6 связей**. Target: **7 узлов, 8 связей**.

[Графы: PNG](02_anger_boiled_over/graphs.png) · [SVG](02_anger_boiled_over/graphs.svg) · [source_graph.csv](02_anger_boiled_over/source_graph.csv) · [target_graph.csv](02_anger_boiled_over/target_graph.csv) · [mapping.csv](02_anger_boiled_over/mapping.csv)

| Source | Target | Соответствие | Уверенность |
| --- | --- | --- | --- |
| vessel | the man | Сосуд соответствует человеку, испытывающему гнев. | 3 |
| boiling liquid | anger | Кипящая жидкость соответствует гневу. | 3 |
| vessel rim | limit of emotional restraint | Край сосуда соответствует пределу сдерживания. | 2 |
| overflow | outburst of anger | Переливание через край соответствует вспышке гнева. | 3 |
| heat | the committee ignoring his warning | Нагрев и игнорирование предупреждения играют роль факторов усиления; это контекстная гипотеза. | 2 |

Переход через границу соответствует утрате сдержанности. Конкретное поведение — крик, жесты или слова — не указано. UP-DOWN остаётся слабой вторичной схемой в HA3; в компактную пару включена основная CONTAINER.

## EXP_18: A flood of joy

> A flood of joy washed over her when the news arrived.

Выражение: **flood of joy washed over her**. Контекст: **when the news arrived**.

Source domain: Physical flood and moving water. Target domain: An overwhelming amount of joy.

Предполагаемый вывод: The news is followed by an overwhelming surge of joy.

Source: **7 узлов, 8 связей**. Target: **7 узлов, 8 связей**.

[Графы: PNG](03_flood_of_joy/graphs.png) · [SVG](03_flood_of_joy/graphs.svg) · [source_graph.csv](03_flood_of_joy/source_graph.csv) · [target_graph.csv](03_flood_of_joy/target_graph.csv) · [mapping.csv](03_flood_of_joy/mapping.csv)

| Source | Target | Соответствие | Уверенность |
| --- | --- | --- | --- |
| overflowing water | flood | Физический разлив соответствует наплыву эмоций (EM18). | 2 |
| water | joy | Вода соответствует радости (EM07), содержанию наплыва. | 2 |
| body in the path of water | the woman | Тело, омываемое водой, соответствует человеку, охваченному радостью. | 2 |
| water current | flood | Течение передаёт динамику того же эмоционального наплыва; это соответствие не один-к-одному. | 2 |

Граница разлива и сила течения подразумеваются: в HA3 обе схемы имеют уверенность 2. Затопление не означает ущерб или опасность в эмоциональном смысле. flood — эмоциональное количество, joy — конкретная эмоция.

Для первой метафоры структура **closure blocks release** соответствует **restraint suppresses expression**; для второй **overflow crosses rim** — **outburst crosses limit of restraint**; для третьей **current washes over body** — **emotional flood overwhelms experiencer**.

В HA2 уже есть `flood_literal → joy` (`metaphorical_source_for`). Третья пара развивает эту связь, сохраняя различие между физическим разливом, наплывом эмоций и радостью.

## Контрольные варианты

**Ошибочные роли:** [mapping.csv](04_bottled_bad_mapping/mapping.csv). Используются неизменённые графы первого примера; роли сдерживания и выражения эмоций намеренно переставлены. Точные ссылки на графы находятся в `cases.json`.

**Буквальный контекст:** [source](05_bottled_literal_context/source_graph.csv), [target](05_bottled_literal_context/target_graph.csv), [mapping](05_bottled_literal_context/mapping.csv). Фраза: “The technician kept the liquid bottled up inside the lab while checking the seal.” Это буквальный контроль, а не новый эмоциональный концепт.

В каждой папке `edge_tests.csv` фиксирует решения по выбранным рёбрам. `omitted` означает отсутствие соответствия узла, `uncovered` — отсутствие подходящей связи между сопоставленными узлами. В отчёте объясняется, как они отличаются от `conflicting`.
