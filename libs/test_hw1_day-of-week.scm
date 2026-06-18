(load "hw1-day-of-week.scm")
(load "unit-test.scm")


(display "\n-=РОБОТ-ПРОВЕРЯЛЬЩИК ВЫПОЛНЯЕТ ТЕСТЫ ДЛЯ day-of-week=-\n\n")


(define tests
  (list (test (day-of-week 04 12 1975) 4)
        (test (day-of-week 04 12 2006) 1)
        (test (day-of-week 29 05 2013) 3)
        (test (day-of-week 01 01 2023) 0)
        (test (day-of-week 1 1 2025) 3)
        (test (day-of-week 2 2 2025) 0)
        (test (day-of-week 3 3 2025) 1)
        (test (day-of-week 4 4 2025) 5)
        (test (day-of-week 5 5 2025) 1)
        (test (day-of-week 6 6 2025) 5)
        (test (day-of-week 7 7 2025) 1)
        (test (day-of-week 8 8 2025) 5)
        (test (day-of-week 9 9 2025) 2)
        (test (day-of-week 10 10 2025) 5)
        (test (day-of-week 11 11 2025) 2)
        (test (day-of-week 12 12 2025) 5)))


(define **test-succeed-COOKIE** (run-tests tests))
