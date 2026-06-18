# Отчёт по лабораторной работе № 1

Отчёт выполняется в разметке Markdown по следующему шаблону:

    % Лабораторная работа № 1. Основы ЯП Scheme и среды разработки DrRacket
    % 1 сентября 2022 г.
    % Вася Пупкин, ИУ9-11Б

    # Цель работы
    ‹переписываете цель работы из задания›

    # Реализация

    ```scheme
    (define (hello name)
      (display "Привет, ")
      (display name)
      (display "!\n"))
    ```

    # Тестирование

    ```
    Welcome to DrRacket, version 6.10.1 [3m].
    Language: R5RS; memory limit: 128 MB.
    > (hello "Вася")
    Привет, Вася!
    > (hello "Пупкин")
    Привет, Пупкин!
    ```

    # Вывод
    ‹пишете, чему научились›

В отчёте приведён лишь необходимый минимум. Можно писать больше и интереснее —
интересные и вдумчивые отчёты поощряются дополнительным баллом.

[Шаблон отчёта](/static/assets/lab-report-template.txt)

Ваш отчёт будет конвертирован в PDF при помощи pandoc следующей командой:

```bash
pandoc \
  --pdf-engine=xelatex \
  -V 'mainfont:Liberation Serif' \
  -V 'monofont:Liberation Mono' \
  "$SOURCE" -o "$PDF"
```
