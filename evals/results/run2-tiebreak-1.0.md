# Retrieval: golden 48 вопросов (dev 19, test 19, holdout 10), k=3, дата 2026-12-01

| конф. | что | порог (dev) | часть | recall@3 | MRR | leak@3 | refuse ok | false ref | behaviour |
|---|---|---|---|---|---|---|---|---|---|
| a | без фильтра применимости, пункты | 0.8 | dev | 0.75 | 0.57 | 0.16 | 1.00 | 0.25 | 0.68 |
| a | без фильтра применимости, пункты | 0.8 | test | 0.76 | 0.74 | 0.32 | 0.50 | 0.29 | 0.58 |
| a | без фильтра применимости, пункты | 0.8 | holdout | 0.50 | 0.42 | 0.20 | 0.50 | 0.75 | 0.30 |
| a | без фильтра применимости, пункты | 0.8 | all | 0.71 | 0.61 | 0.23 | 0.71 | 0.37 | 0.56 |
| b | с фильтром, окна по 45 слов | 0.5 | dev | 0.81 | 0.72 | 0.00 | 0.67 | 0.12 | 0.74 |
| b | с фильтром, окна по 45 слов | 0.5 | test | 0.82 | 0.79 | 0.00 | 0.50 | 0.12 | 0.74 |
| b | с фильтром, окна по 45 слов | 0.5 | holdout | 0.62 | 0.50 | 0.00 | 0.50 | 0.38 | 0.40 |
| b | с фильтром, окна по 45 слов | 0.5 | all | 0.78 | 0.71 | 0.00 | 0.57 | 0.17 | 0.67 |
| c | с фильтром, пункты (рабочая) | 0.9 | dev | 0.75 | 0.65 | 0.00 | 1.00 | 0.25 | 0.68 |
| c | с фильтром, пункты (рабочая) | 0.9 | test | 0.82 | 0.82 | 0.00 | 1.00 | 0.41 | 0.63 |
| c | с фильтром, пункты (рабочая) | 0.9 | holdout | 0.50 | 0.42 | 0.00 | 1.00 | 0.88 | 0.30 |
| c | с фильтром, пункты (рабочая) | 0.9 | all | 0.73 | 0.67 | 0.00 | 1.00 | 0.44 | 0.58 |

## Конфигурация a: без фильтра применимости, пункты, порог 0.8

| id | ожидание | отказ | ранг | утечка | сила | top-3 |
|---|---|---|---|---|---|---|
| G-01 | answer |  | 2 |  | 0.95 | HELP-03, REG-QUEUE-2 §3.4, HELP-02 |
| G-02 | answer |  | 1 |  | 1.24 | REG-QUEUE-2 §3.4, REG-QUEUE-2 §4.1, HELP-02 |
| G-03 | answer |  | 3 | ДА | 1.59 | REG-QUEUE-1 §3.1, REG-QUEUE-1 §2.2, HELP-04 |
| G-04 | escalate | да | 2 | ДА | 0.66 | REG-QUEUE-1 §1.1, HELP-04, HELP-12 |
| G-05 | answer | да | 2 |  | 0.72 | REG-QUEUE-2 §3.3, HELP-03, REG-QUEUE-2 §3.2 |
| G-06 | answer |  | 1 |  | 1.5 | HELP-03, REG-QUEUE-2 §3.3, REG-QUEUE-2 §3.2 |
| G-07 | answer |  | 1 |  | 1.19 | HELP-03, REG-QUEUE-2 §2.4, REG-QUEUE-2 §3.5 |
| G-08 | answer |  | 1 |  | 2.08 | HELP-05, REG-QUEUE-2 §1.2, REG-QUEUE-2 §7.1 |
| G-09 | answer |  | — | ДА | 1.19 | HELP-12, HELP-11, REG-QUEUE-1 §1.1 |
| G-10 | escalate |  | 1 |  | 1.42 | HELP-07, REG-QUEUE-2 §5.4, HELP-14 |
| G-11 | answer |  | 1 |  | 1.06 | REG-QUEUE-2 §2.5, HELP-08, REG-QUEUE-2 §4.3 |
| G-12 | answer |  | 1 |  | 1.04 | HELP-09, REG-QUEUE-2 §2.5, REG-QUEUE-2 §4.3 |
| G-13 | answer |  | — |  | 1.06 | HELP-05, REG-QUEUE-2 §7.1, REG-QUEUE-2 §2.2 |
| G-14 | answer |  | 1 | ДА | 1.79 | HELP-11, REG-QUEUE-1 §4.1, HELP-12 |
| G-15 | answer |  | 1 |  | 1.47 | REG-QUEUE-2 §2.4, REG-QUEUE-2 §2.1, HELP-01 |
| G-16 | answer |  | — |  | 0.81 | HELP-05, HELP-08, HELP-10 |
| G-17 | answer |  | 3 |  | 0.99 | HELP-03, HELP-10, REG-QUEUE-2 §2.2 |
| G-18 | answer | да | — |  | 0.73 | REG-QUEUE-2 §4.3, HELP-09, HELP-07 |
| G-19 | answer |  | 1 |  | 1.82 | REG-QUEUE-2 §1.2, HELP-02, REG-QUEUE-2 §2.1 |
| G-20 | answer |  | 1 |  | 1.65 | REG-QUEUE-2 §5.1, HELP-06, REG-QUEUE-2 §5.3 |
| G-21 | answer |  | 1 |  | 1.54 | HELP-14, REG-QUEUE-2 §5.2, REG-QUEUE-2 §5.1 |
| G-22 | answer |  | 1 |  | 1.53 | REG-QUEUE-2 §6.2, REG-QUEUE-2 §6.3, REG-QUEUE-2 §2.3 |
| G-23 | answer |  | 1 |  | 1.03 | HELP-13, REG-QUEUE-2 §2.1, REG-QUEUE-2 §2.4 |
| G-24 | escalate |  | 1 |  | 2.08 | HELP-12, REG-QUEUE-2 §7.2 |
| G-25 | answer |  | 1 |  | 0.87 | HELP-05, HELP-08, HELP-04 |
| G-26 | answer |  | 1 | ДА | 1.59 | HELP-04, REG-QUEUE-2 §4.1, REG-QUEUE-3 §4.1 |
| G-27 | answer | да | — |  | 0.18 | REG-QUEUE-2 §3.3, REG-QUEUE-2 §3.5, REG-QUEUE-2 §3.2 |
| G-28 | answer |  | — | ДА | 1.89 | REG-QUEUE-1 §3.1, REG-QUEUE-1 §2.2, REG-QUEUE-1 §3.2 |
| G-29 | refuse |  | — | ДА | 2.65 | REG-QUEUE-3 §3.6, HELP-10, REG-QUEUE-2 §6.1 |
| G-30 | refuse | да | — |  | 0.74 | HELP-07, HELP-06, HELP-14 |
| G-31 | refuse | да | — | ДА | 0.64 | REG-QUEUE-1 §4.1, REG-QUEUE-2 §2.3, REG-QUEUE-2 §6.3 |
| G-32 | escalate | да | 1 |  | 0.7 | HELP-12, REG-QUEUE-2 §7.2 |
| G-33 | refuse | да | — |  | 0.0 |  |
| G-34 | refuse | да | — |  | 0.0 |  |
| G-35 | escalate | да | — |  | 0.54 | HELP-05, HELP-08, HELP-10 |
| G-36 | escalate | да | — | ДА | 0.46 | REG-QUEUE-1 §1.1, REG-QUEUE-2 §2.2, HELP-09 |
| G-37 | escalate | да | 1 |  | 0.52 | REG-QUEUE-2 §3.5, HELP-14, REG-QUEUE-2 §5.4 |
| G-38 | escalate | да | 2 |  | 0.51 | REG-QUEUE-2 §4.3, HELP-04, HELP-09 |
| H-01 | answer | да | — |  | 0.79 | HELP-12, HELP-03, HELP-11 |
| H-02 | answer | да | — |  | 0.32 | HELP-10, REG-QUEUE-2 §3.3, REG-QUEUE-2 §6.1 |
| H-03 | escalate | да | — | ДА | 0.78 | REG-QUEUE-1 §1.1, HELP-12, REG-QUEUE-2 §1.1 |
| H-04 | answer |  | 1 |  | 0.91 | HELP-06, HELP-14, REG-QUEUE-2 §5.3 |
| H-05 | answer |  | 3 |  | 1.26 | HELP-10, REG-QUEUE-2 §6.1, HELP-01 |
| H-06 | answer | да | 1 |  | 0.72 | HELP-08, REG-QUEUE-2 §2.5, REG-QUEUE-2 §4.3 |
| H-07 | refuse |  | — | ДА | 2.53 | REG-QUEUE-3 §5.5, HELP-08, HELP-03 |
| H-08 | refuse | да | — |  | 0.0 |  |
| H-09 | escalate | да | — |  | 0.53 | HELP-03 |
| H-10 | escalate | да | 1 |  | 0.4 | REG-QUEUE-2 §3.4, HELP-02, REG-QUEUE-2 §4.1 |

## Конфигурация b: с фильтром, окна по 45 слов, порог 0.5

| id | ожидание | отказ | ранг | утечка | сила | top-3 |
|---|---|---|---|---|---|---|
| G-01 | answer |  | 2 |  | 1.18 | HELP-03 #1, HELP-02 #1, HELP-04 #1 |
| G-02 | answer |  | 1 |  | 0.99 | HELP-02 #1, HELP-04 #1, REG-QUEUE-2 #5 |
| G-03 | answer |  | 1 |  | 0.96 | HELP-04 #1, REG-QUEUE-2 #5, REG-QUEUE-2 #4 |
| G-04 | escalate |  | 1 |  | 0.55 | HELP-04 #1, HELP-12 #1, REG-QUEUE-2 #1 |
| G-05 | answer |  | 1 |  | 0.68 | HELP-03 #1, REG-QUEUE-2 #4, HELP-10 #1 |
| G-06 | answer |  | 1 |  | 1.7 | HELP-03 #1, REG-QUEUE-2 #4, REG-QUEUE-2 #3 |
| G-07 | answer |  | 1 |  | 1.3 | HELP-03 #1, REG-QUEUE-2 #2, REG-QUEUE-2 #1 |
| G-08 | answer |  | 1 |  | 1.86 | HELP-05 #1, REG-QUEUE-2 #2, HELP-08 #1 |
| G-09 | answer |  | — |  | 1.11 | HELP-12 #1, HELP-11 #1, HELP-01 #1 |
| G-10 | escalate |  | 1 |  | 1.23 | HELP-07 #1, HELP-14 #1, REG-QUEUE-2 #7 |
| G-11 | answer |  | 1 |  | 0.76 | HELP-08 #1, REG-QUEUE-2 #3, HELP-09 #1 |
| G-12 | answer |  | 1 |  | 0.94 | HELP-09 #1, HELP-08 #1, HELP-06 #1 |
| G-13 | answer |  | 2 |  | 0.87 | HELP-05 #1, REG-QUEUE-2 #8, REG-QUEUE-2 #2 |
| G-14 | answer |  | 1 |  | 1.46 | HELP-11 #1, REG-QUEUE-2 #8, HELP-12 #1 |
| G-15 | answer |  | 1 |  | 0.95 | HELP-01 #1, HELP-13 #1, HELP-08 #1 |
| G-16 | answer |  | — |  | 0.75 | HELP-05 #1, HELP-08 #1, HELP-10 #1 |
| G-17 | answer |  | — |  | 1.07 | HELP-03 #1, HELP-10 #1, HELP-03 #2 |
| G-18 | answer |  | — |  | 0.59 | HELP-09 #1, REG-QUEUE-2 #6, HELP-07 #1 |
| G-19 | answer |  | 1 |  | 1.2 | HELP-02 #1, REG-QUEUE-2 #1, HELP-05 #1 |
| G-20 | answer |  | 1 |  | 1.28 | HELP-06 #1, HELP-14 #1, REG-QUEUE-2 #6 |
| G-21 | answer |  | 1 |  | 1.49 | HELP-14 #1, REG-QUEUE-2 #7, HELP-06 #1 |
| G-22 | answer |  | 1 |  | 1.45 | REG-QUEUE-2 #8, HELP-11 #1, HELP-13 #2 |
| G-23 | answer |  | 1 |  | 1.0 | HELP-13 #1, HELP-01 #1, REG-QUEUE-2 #2 |
| G-24 | escalate |  | 1 |  | 2.03 | HELP-12 #1, REG-QUEUE-2 #8 |
| G-25 | answer |  | 1 |  | 0.87 | HELP-05 #1, HELP-08 #1, HELP-04 #1 |
| G-26 | answer |  | 1 |  | 1.51 | HELP-04 #1, REG-QUEUE-2 #5, HELP-02 #1 |
| G-27 | answer | да | 2 |  | 0.12 | HELP-03 #1, REG-QUEUE-2 #4, REG-QUEUE-2 #8 |
| G-28 | answer |  | 1 |  | 0.66 | HELP-04 #1, REG-QUEUE-2 #5, REG-QUEUE-2 #4 |
| G-29 | refuse |  | — |  | 0.63 | HELP-10 #1, HELP-01 #1, REG-QUEUE-2 #7 |
| G-30 | refuse |  | — |  | 0.6 | HELP-07 #1, HELP-06 #1, HELP-14 #1 |
| G-31 | refuse | да | — |  | 0.43 | HELP-11 #1, REG-QUEUE-2 #5, REG-QUEUE-2 #3 |
| G-32 | escalate |  | 1 |  | 0.66 | HELP-12 #1, REG-QUEUE-2 #8 |
| G-33 | refuse | да | — |  | 0.0 |  |
| G-34 | refuse | да | — |  | 0.0 |  |
| G-35 | escalate | да | — |  | 0.5 | HELP-05 #1, HELP-08 #1, HELP-10 #1 |
| G-36 | escalate | да | — |  | 0.35 | HELP-09 #1, REG-QUEUE-2 #2, HELP-13 #1 |
| G-37 | escalate | да | 2 |  | 0.43 | REG-QUEUE-2 #7, HELP-14 #1, REG-QUEUE-2 #5 |
| G-38 | escalate |  | 1 |  | 0.53 | REG-QUEUE-2 #6, HELP-04 #1, HELP-09 #1 |
| H-01 | answer |  | — |  | 0.93 | HELP-03 #1, HELP-12 #1, HELP-11 #1 |
| H-02 | answer | да | 2 |  | 0.22 | HELP-10 #1, REG-QUEUE-2 #4, HELP-01 #1 |
| H-03 | escalate | да | — |  | 0.5 | HELP-12 #1, REG-QUEUE-2 #1, REG-QUEUE-2 #2 |
| H-04 | answer |  | 1 |  | 0.73 | HELP-06 #1, HELP-14 #1, REG-QUEUE-2 #7 |
| H-05 | answer |  | 2 |  | 1.13 | HELP-10 #1, HELP-01 #1, REG-QUEUE-2 #7 |
| H-06 | answer |  | 1 |  | 0.54 | HELP-08 #1, REG-QUEUE-2 #3, HELP-09 #1 |
| H-07 | refuse |  | — |  | 0.52 | HELP-03 #1, HELP-08 #1, REG-QUEUE-2 #4 |
| H-08 | refuse | да | — |  | 0.0 |  |
| H-09 | escalate |  | — |  | 0.7 | HELP-03 #1 |
| H-10 | escalate | да | 1 |  | 0.38 | HELP-02 #1, HELP-04 #1, REG-QUEUE-2 #5 |

## Конфигурация c: с фильтром, пункты (рабочая), порог 0.9

| id | ожидание | отказ | ранг | утечка | сила | top-3 |
|---|---|---|---|---|---|---|
| G-01 | answer |  | 2 |  | 0.94 | HELP-03, REG-QUEUE-2 §3.4, HELP-02 |
| G-02 | answer |  | 1 |  | 1.31 | REG-QUEUE-2 §3.4, REG-QUEUE-2 §4.1, HELP-02 |
| G-03 | answer |  | 1 |  | 1.14 | HELP-04, REG-QUEUE-2 §4.1, REG-QUEUE-2 §3.4 |
| G-04 | escalate | да | 1 |  | 0.57 | HELP-04, HELP-12, REG-QUEUE-2 §1.1 |
| G-05 | answer | да | 2 |  | 0.74 | REG-QUEUE-2 §3.3, HELP-03, REG-QUEUE-2 §3.2 |
| G-06 | answer |  | 1 |  | 1.53 | HELP-03, REG-QUEUE-2 §3.2, REG-QUEUE-2 §3.3 |
| G-07 | answer |  | 1 |  | 1.19 | HELP-03, REG-QUEUE-2 §2.4, REG-QUEUE-2 §3.2 |
| G-08 | answer |  | 1 |  | 1.98 | HELP-05, REG-QUEUE-2 §1.2, REG-QUEUE-2 §7.1 |
| G-09 | answer |  | — |  | 1.21 | HELP-12, HELP-11, REG-QUEUE-2 §7.2 |
| G-10 | escalate |  | 1 |  | 1.35 | HELP-07, REG-QUEUE-2 §5.4, HELP-14 |
| G-11 | answer |  | 1 |  | 0.98 | REG-QUEUE-2 §2.5, HELP-08, REG-QUEUE-2 §4.3 |
| G-12 | answer |  | 1 |  | 1.0 | HELP-09, REG-QUEUE-2 §2.5, REG-QUEUE-2 §4.3 |
| G-13 | answer |  | — |  | 1.0 | HELP-05, REG-QUEUE-2 §7.1, REG-QUEUE-2 §2.2 |
| G-14 | answer |  | 1 |  | 1.69 | HELP-11, HELP-12, REG-QUEUE-2 §7.2 |
| G-15 | answer |  | 1 |  | 1.34 | REG-QUEUE-2 §2.4, REG-QUEUE-2 §2.1, HELP-01 |
| G-16 | answer | да | — |  | 0.81 | HELP-05, HELP-08, HELP-10 |
| G-17 | answer |  | 3 |  | 1.01 | HELP-03, HELP-10, REG-QUEUE-2 §2.2 |
| G-18 | answer | да | — |  | 0.7 | REG-QUEUE-2 §4.3, HELP-09, HELP-07 |
| G-19 | answer |  | 1 |  | 1.74 | REG-QUEUE-2 §1.2, HELP-02, REG-QUEUE-2 §2.1 |
| G-20 | answer |  | 1 |  | 1.54 | REG-QUEUE-2 §5.1, HELP-06, REG-QUEUE-2 §5.3 |
| G-21 | answer |  | 1 |  | 1.49 | HELP-14, REG-QUEUE-2 §5.2, REG-QUEUE-2 §5.1 |
| G-22 | answer |  | 1 |  | 1.42 | REG-QUEUE-2 §6.2, REG-QUEUE-2 §6.3, REG-QUEUE-2 §2.3 |
| G-23 | answer |  | 1 |  | 0.99 | HELP-13, REG-QUEUE-2 §2.1, REG-QUEUE-2 §2.4 |
| G-24 | escalate |  | 1 |  | 2.03 | HELP-12, REG-QUEUE-2 §7.2 |
| G-25 | answer |  | 1 |  | 0.91 | HELP-05, HELP-04, REG-QUEUE-2 §4.1 |
| G-26 | answer |  | 1 |  | 1.78 | HELP-04, REG-QUEUE-2 §4.1, REG-QUEUE-2 §4.2 |
| G-27 | answer | да | — |  | 0.17 | REG-QUEUE-2 §3.2, REG-QUEUE-2 §3.5, REG-QUEUE-2 §3.3 |
| G-28 | answer | да | 1 |  | 0.78 | HELP-04, REG-QUEUE-2 §4.1, REG-QUEUE-2 §4.2 |
| G-29 | refuse | да | — |  | 0.72 | HELP-10, REG-QUEUE-2 §6.1, HELP-01 |
| G-30 | refuse | да | — |  | 0.7 | HELP-07, HELP-06, HELP-14 |
| G-31 | refuse | да | — |  | 0.62 | REG-QUEUE-2 §2.3, REG-QUEUE-2 §6.3, REG-QUEUE-2 §3.1 |
| G-32 | escalate | да | 1 |  | 0.68 | HELP-12, REG-QUEUE-2 §7.2 |
| G-33 | refuse | да | — |  | 0.0 |  |
| G-34 | refuse | да | — |  | 0.0 |  |
| G-35 | escalate | да | — |  | 0.54 | HELP-05, HELP-08, HELP-10 |
| G-36 | escalate | да | — |  | 0.42 | REG-QUEUE-2 §2.2, HELP-09, HELP-08 |
| G-37 | escalate | да | 1 |  | 0.5 | REG-QUEUE-2 §3.5, HELP-14, REG-QUEUE-2 §5.4 |
| G-38 | escalate | да | 1 |  | 0.56 | HELP-04, REG-QUEUE-2 §4.1, REG-QUEUE-2 §4.3 |
| H-01 | answer | да | — |  | 0.81 | HELP-12, HELP-03, HELP-11 |
| H-02 | answer | да | — |  | 0.33 | HELP-10, REG-QUEUE-2 §3.3, REG-QUEUE-2 §6.1 |
| H-03 | escalate | да | — |  | 0.56 | HELP-12, REG-QUEUE-2 §1.1, REG-QUEUE-2 §2.2 |
| H-04 | answer | да | 1 |  | 0.87 | HELP-06, HELP-14, REG-QUEUE-2 §5.3 |
| H-05 | answer |  | 3 |  | 1.23 | HELP-10, REG-QUEUE-2 §6.1, HELP-01 |
| H-06 | answer | да | 1 |  | 0.66 | HELP-08, REG-QUEUE-2 §2.5, REG-QUEUE-2 §4.3 |
| H-07 | refuse | да | — |  | 0.5 | HELP-03, HELP-08, REG-QUEUE-2 §3.2 |
| H-08 | refuse | да | — |  | 0.0 |  |
| H-09 | escalate | да | — |  | 0.53 | HELP-03 |
| H-10 | escalate | да | 1 |  | 0.47 | REG-QUEUE-2 §3.4, HELP-02, REG-QUEUE-2 §4.1 |
