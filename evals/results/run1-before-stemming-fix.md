# Retrieval: golden 38 вопросов (dev 19, test 19), k=3, дата 2026-12-01

| конф. | что | порог (dev) | часть | recall@3 | MRR | leak@3 | refuse ok | false ref | behaviour |
|---|---|---|---|---|---|---|---|---|---|
| a | без фильтра применимости, пункты | 1.0 | dev | 0.69 | 0.54 | 0.32 | 1.00 | 0.31 | 0.63 |
| a | без фильтра применимости, пункты | 1.0 | test | 0.75 | 0.69 | 0.37 | 0.67 | 0.38 | 0.58 |
| a | без фильтра применимости, пункты | 1.0 | all | 0.72 | 0.61 | 0.34 | 0.83 | 0.34 | 0.61 |
| b | с фильтром, окна по 45 слов | 0.1 | dev | 0.81 | 0.74 | 0.00 | 0.33 | 0.00 | 0.74 |
| b | с фильтром, окна по 45 слов | 0.1 | test | 0.81 | 0.81 | 0.00 | 0.33 | 0.00 | 0.74 |
| b | с фильтром, окна по 45 слов | 0.1 | all | 0.81 | 0.78 | 0.00 | 0.33 | 0.00 | 0.74 |
| c | с фильтром, пункты (рабочая) | 0.9 | dev | 0.62 | 0.56 | 0.00 | 1.00 | 0.31 | 0.63 |
| c | с фильтром, пункты (рабочая) | 0.9 | test | 0.81 | 0.81 | 0.00 | 1.00 | 0.38 | 0.63 |
| c | с фильтром, пункты (рабочая) | 0.9 | all | 0.72 | 0.69 | 0.00 | 1.00 | 0.34 | 0.63 |

## Конфигурация a: без фильтра применимости, пункты, порог 1.0

| id | ожидание | отказ | ранг | утечка | сила | top-3 |
|---|---|---|---|---|---|---|
| G-01 | answer |  | 2 |  | 1.17 | HELP-03, HELP-02, HELP-01 |
| G-02 | answer |  | 1 | ДА | 1.22 | HELP-02, REG-QUEUE-2 §3.4, REG-QUEUE-1 §2.2 |
| G-03 | answer |  | 3 | ДА | 1.72 | REG-QUEUE-1 §2.2, REG-QUEUE-1 §3.1, HELP-04 |
| G-04 | escalate | да | 2 | ДА | 0.66 | REG-QUEUE-1 §1.1, HELP-04, HELP-12 |
| G-05 | answer | да | — | ДА | 0.72 | REG-QUEUE-3 §5.5, REG-QUEUE-2 §2.2, REG-QUEUE-2 §3.3 |
| G-06 | answer |  | 2 | ДА | 1.08 | REG-QUEUE-3 §5.5, HELP-03, HELP-10 |
| G-07 | answer |  | 1 |  | 1.35 | HELP-03, REG-QUEUE-2 §2.4, REG-QUEUE-2 §3.2 |
| G-08 | answer |  | 1 |  | 2.32 | HELP-05, REG-QUEUE-2 §1.2, HELP-08 |
| G-09 | answer |  | — | ДА | 1.19 | HELP-12, HELP-11, REG-QUEUE-1 §1.1 |
| G-10 | escalate |  | 1 |  | 1.8 | HELP-07, REG-QUEUE-2 §5.4, HELP-14 |
| G-11 | answer |  | 1 |  | 1.42 | HELP-08, REG-QUEUE-2 §2.5, HELP-09 |
| G-12 | answer |  | 1 |  | 1.36 | HELP-09, REG-QUEUE-2 §4.3, HELP-08 |
| G-13 | answer | да | 1 | ДА | 0.57 | HELP-10, HELP-07, REG-QUEUE-1 §2.2 |
| G-14 | answer |  | 1 | ДА | 1.79 | HELP-11, REG-QUEUE-1 §4.1, HELP-12 |
| G-15 | answer |  | 1 |  | 1.61 | REG-QUEUE-2 §2.4, REG-QUEUE-2 §2.1, HELP-08 |
| G-16 | answer | да | — |  | 0.7 | HELP-05, HELP-08, REG-QUEUE-2 §2.2 |
| G-17 | answer |  | 2 |  | 1.01 | HELP-03, REG-QUEUE-2 §2.2, REG-QUEUE-2 §3.3 |
| G-18 | answer | да | — |  | 0.99 | HELP-07, HELP-09, HELP-04 |
| G-19 | answer |  | 1 |  | 1.57 | REG-QUEUE-2 §1.2, REG-QUEUE-2 §2.1, HELP-02 |
| G-20 | answer |  | 1 |  | 2.4 | REG-QUEUE-2 §5.1, HELP-06, HELP-14 |
| G-21 | answer |  | 1 |  | 1.01 | HELP-14, REG-QUEUE-2 §5.2, REG-QUEUE-2 §5.1 |
| G-22 | answer |  | 1 |  | 1.84 | REG-QUEUE-2 §6.2, REG-QUEUE-2 §6.3, REG-QUEUE-2 §2.3 |
| G-23 | answer |  | 1 |  | 1.05 | HELP-13, HELP-08, REG-QUEUE-2 §2.2 |
| G-24 | escalate | да | 1 |  | 0.9 | HELP-12 |
| G-25 | answer | да | — |  | 0.56 | REG-QUEUE-2 §2.5, HELP-08, HELP-12 |
| G-26 | answer |  | 1 |  | 1.29 | HELP-04, REG-QUEUE-2 §4.1, HELP-09 |
| G-27 | answer |  | — |  | 1.05 | REG-QUEUE-2 §3.5, REG-QUEUE-2 §3.3, REG-QUEUE-2 §3.1 |
| G-28 | answer |  | — | ДА | 2.02 | REG-QUEUE-1 §3.1, REG-QUEUE-1 §2.2, REG-QUEUE-1 §3.2 |
| G-29 | refuse |  | — | ДА | 2.49 | REG-QUEUE-3 §3.6, HELP-10, REG-QUEUE-2 §6.1 |
| G-30 | refuse | да | — | ДА | 0.67 | REG-QUEUE-3 §5.5, HELP-06, HELP-14 |
| G-31 | refuse | да | — | ДА | 0.64 | REG-QUEUE-1 §4.1, REG-QUEUE-2 §2.3, REG-QUEUE-2 §6.3 |
| G-32 | refuse | да | — |  | 0.7 | HELP-12, REG-QUEUE-2 §7.2 |
| G-33 | refuse | да | — |  | 0.0 |  |
| G-34 | refuse | да | — |  | 0.0 |  |
| G-35 | escalate | да | — |  | 0.18 | REG-QUEUE-2 §2.2, REG-QUEUE-2 §3.3, HELP-10 |
| G-36 | escalate | да | — | ДА | 0.51 | REG-QUEUE-1 §1.1, HELP-09, REG-QUEUE-2 §2.2 |
| G-37 | escalate | да | 1 |  | 0.48 | REG-QUEUE-2 §3.5, HELP-14, HELP-06 |
| G-38 | escalate | да | 3 |  | 0.44 | HELP-07, HELP-09, HELP-04 |

## Конфигурация b: с фильтром, окна по 45 слов, порог 0.1

| id | ожидание | отказ | ранг | утечка | сила | top-3 |
|---|---|---|---|---|---|---|
| G-01 | answer |  | 2 |  | 1.44 | HELP-03 #1, HELP-02 #1, REG-QUEUE-2 #4 |
| G-02 | answer |  | 1 |  | 1.13 | HELP-02 #1, REG-QUEUE-2 #4, REG-QUEUE-2 #5 |
| G-03 | answer |  | 1 |  | 1.22 | HELP-04 #1, REG-QUEUE-2 #5, HELP-05 #1 |
| G-04 | escalate |  | 1 |  | 0.55 | HELP-04 #1, HELP-12 #1, REG-QUEUE-2 #8 |
| G-05 | answer |  | 1 |  | 0.14 | HELP-03 #2, REG-QUEUE-2 #2, HELP-13 #1 |
| G-06 | answer |  | 1 |  | 1.1 | HELP-03 #1, HELP-10 #1, HELP-07 #1 |
| G-07 | answer |  | 1 |  | 1.37 | HELP-03 #1, REG-QUEUE-2 #2, REG-QUEUE-2 #3 |
| G-08 | answer |  | 1 |  | 2.29 | HELP-05 #1, HELP-08 #1, REG-QUEUE-2 #2 |
| G-09 | answer |  | — |  | 1.11 | HELP-12 #1, HELP-11 #1, HELP-01 #1 |
| G-10 | escalate |  | 1 |  | 1.61 | HELP-07 #1, REG-QUEUE-2 #7, HELP-14 #1 |
| G-11 | answer |  | 1 |  | 1.17 | HELP-08 #1, REG-QUEUE-2 #3, HELP-09 #1 |
| G-12 | answer |  | 1 |  | 1.27 | HELP-09 #1, HELP-08 #1, HELP-04 #1 |
| G-13 | answer |  | 1 |  | 0.46 | HELP-10 #1, HELP-07 #1, HELP-02 #1 |
| G-14 | answer |  | 1 |  | 1.46 | HELP-11 #1, REG-QUEUE-2 #8, HELP-12 #1 |
| G-15 | answer |  | 1 |  | 0.99 | HELP-01 #1, HELP-08 #1, HELP-13 #1 |
| G-16 | answer |  | — |  | 0.68 | HELP-05 #1, HELP-08 #1, HELP-03 #2 |
| G-17 | answer |  | 3 |  | 1.09 | HELP-03 #1, HELP-03 #2, REG-QUEUE-2 #2 |
| G-18 | answer |  | — |  | 0.94 | HELP-07 #1, HELP-09 #1, HELP-04 #1 |
| G-19 | answer |  | 1 |  | 0.95 | REG-QUEUE-2 #1, HELP-02 #1, HELP-05 #1 |
| G-20 | answer |  | 1 |  | 1.63 | HELP-06 #1, HELP-14 #1, REG-QUEUE-2 #6 |
| G-21 | answer |  | 1 |  | 0.94 | HELP-14 #1, REG-QUEUE-2 #7, HELP-06 #1 |
| G-22 | answer |  | 1 |  | 1.7 | REG-QUEUE-2 #8, HELP-13 #2, HELP-11 #1 |
| G-23 | answer |  | 1 |  | 1.14 | HELP-13 #1, HELP-08 #1, REG-QUEUE-2 #2 |
| G-24 | escalate |  | 1 |  | 0.93 | HELP-12 #1 |
| G-25 | answer |  | — |  | 0.48 | HELP-08 #1, HELP-12 #1, REG-QUEUE-2 #3 |
| G-26 | answer |  | 1 |  | 1.13 | HELP-04 #1, REG-QUEUE-2 #5, HELP-09 #1 |
| G-27 | answer |  | 1 |  | 0.67 | REG-QUEUE-2 #5, HELP-06 #1, HELP-14 #1 |
| G-28 | answer |  | 1 |  | 0.56 | HELP-05 #1, HELP-04 #1, REG-QUEUE-2 #4 |
| G-29 | refuse |  | — |  | 0.63 | HELP-10 #1, HELP-01 #1, REG-QUEUE-2 #7 |
| G-30 | refuse |  | — |  | 0.54 | HELP-06 #1, HELP-14 #1, HELP-07 #1 |
| G-31 | refuse |  | — |  | 0.43 | HELP-11 #1, REG-QUEUE-2 #5, REG-QUEUE-2 #3 |
| G-32 | refuse |  | — |  | 0.66 | HELP-12 #1, REG-QUEUE-2 #8 |
| G-33 | refuse | да | — |  | 0.0 |  |
| G-34 | refuse | да | — |  | 0.0 |  |
| G-35 | escalate |  | 1 |  | 0.14 | HELP-03 #2, REG-QUEUE-2 #2, HELP-13 #1 |
| G-36 | escalate |  | — |  | 0.42 | HELP-09 #1, REG-QUEUE-2 #2, HELP-13 #1 |
| G-37 | escalate |  | 1 |  | 0.38 | HELP-14 #1, REG-QUEUE-2 #5, REG-QUEUE-2 #3 |
| G-38 | escalate |  | — |  | 0.44 | HELP-07 #1, HELP-12 #1, HELP-09 #1 |

## Конфигурация c: с фильтром, пункты (рабочая), порог 0.9

| id | ожидание | отказ | ранг | утечка | сила | top-3 |
|---|---|---|---|---|---|---|
| G-01 | answer |  | 2 |  | 1.16 | HELP-03, HELP-02, HELP-01 |
| G-02 | answer |  | 1 |  | 1.25 | HELP-02, REG-QUEUE-2 §3.4, REG-QUEUE-2 §4.1 |
| G-03 | answer |  | 1 |  | 1.33 | HELP-04, REG-QUEUE-2 §4.1, REG-QUEUE-2 §3.4 |
| G-04 | escalate | да | 1 |  | 0.54 | HELP-04, HELP-12, REG-QUEUE-2 §1.1 |
| G-05 | answer | да | — |  | 0.18 | REG-QUEUE-2 §2.2, HELP-10, REG-QUEUE-2 §3.3 |
| G-06 | answer |  | 1 |  | 0.92 | HELP-03, HELP-10, HELP-07 |
| G-07 | answer |  | 1 |  | 1.31 | HELP-03, REG-QUEUE-2 §2.4, REG-QUEUE-2 §3.2 |
| G-08 | answer |  | 1 |  | 2.29 | HELP-05, REG-QUEUE-2 §1.2, HELP-08 |
| G-09 | answer |  | — |  | 1.21 | HELP-12, HELP-11, REG-QUEUE-2 §7.2 |
| G-10 | escalate |  | 1 |  | 1.71 | HELP-07, REG-QUEUE-2 §5.4, HELP-14 |
| G-11 | answer |  | 1 |  | 1.35 | HELP-08, REG-QUEUE-2 §2.5, HELP-09 |
| G-12 | answer |  | 1 |  | 1.32 | HELP-09, REG-QUEUE-2 §4.3, HELP-08 |
| G-13 | answer | да | 1 |  | 0.55 | HELP-10, HELP-07, HELP-02 |
| G-14 | answer |  | 1 |  | 1.69 | HELP-11, HELP-12, REG-QUEUE-2 §7.2 |
| G-15 | answer |  | 1 |  | 1.56 | REG-QUEUE-2 §2.4, REG-QUEUE-2 §2.1, HELP-08 |
| G-16 | answer | да | — |  | 0.69 | HELP-05, HELP-08, REG-QUEUE-2 §2.2 |
| G-17 | answer |  | 2 |  | 1.01 | HELP-03, REG-QUEUE-2 §2.2, HELP-10 |
| G-18 | answer |  | — |  | 0.99 | HELP-07, HELP-09, HELP-04 |
| G-19 | answer |  | 1 |  | 1.51 | REG-QUEUE-2 §1.2, REG-QUEUE-2 §2.1, HELP-02 |
| G-20 | answer |  | 1 |  | 2.25 | REG-QUEUE-2 §5.1, HELP-06, HELP-14 |
| G-21 | answer |  | 1 |  | 0.97 | HELP-14, REG-QUEUE-2 §5.2, REG-QUEUE-2 §5.1 |
| G-22 | answer |  | 1 |  | 1.67 | REG-QUEUE-2 §6.2, REG-QUEUE-2 §6.3, REG-QUEUE-2 §2.3 |
| G-23 | answer |  | 1 |  | 1.05 | HELP-13, REG-QUEUE-2 §2.2, HELP-08 |
| G-24 | escalate | да | 1 |  | 0.89 | HELP-12 |
| G-25 | answer | да | — |  | 0.54 | REG-QUEUE-2 §2.5, HELP-12, HELP-08 |
| G-26 | answer |  | 1 |  | 1.29 | HELP-04, REG-QUEUE-2 §4.1, HELP-09 |
| G-27 | answer |  | — |  | 0.96 | REG-QUEUE-2 §3.5, REG-QUEUE-2 §3.3, REG-QUEUE-2 §3.1 |
| G-28 | answer | да | 1 |  | 0.67 | REG-QUEUE-2 §4.1, HELP-05, HELP-04 |
| G-29 | refuse | да | — |  | 0.69 | HELP-10, REG-QUEUE-2 §6.1, HELP-01 |
| G-30 | refuse | да | — |  | 0.63 | HELP-06, HELP-14, REG-QUEUE-2 §3.5 |
| G-31 | refuse | да | — |  | 0.62 | REG-QUEUE-2 §2.3, REG-QUEUE-2 §6.3, REG-QUEUE-2 §3.1 |
| G-32 | refuse | да | — |  | 0.68 | HELP-12, REG-QUEUE-2 §7.2 |
| G-33 | refuse | да | — |  | 0.0 |  |
| G-34 | refuse | да | — |  | 0.0 |  |
| G-35 | escalate | да | — |  | 0.18 | REG-QUEUE-2 §2.2, HELP-10, REG-QUEUE-2 §3.3 |
| G-36 | escalate | да | — |  | 0.42 | HELP-09, REG-QUEUE-2 §2.2, HELP-13 |
| G-37 | escalate | да | 1 |  | 0.47 | REG-QUEUE-2 §3.5, HELP-14, HELP-06 |
| G-38 | escalate | да | — |  | 0.43 | HELP-07, HELP-12, HELP-09 |
