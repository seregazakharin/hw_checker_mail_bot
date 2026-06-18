(load "hw4-memo-lazy.scm")
(load "unit-test.scm")


(display "\n-=РОБОТ-ПРОВЕРЯЛЬЩИК ВЫПОЛНЯЕТ ТЕСТЫ ДЛЯ memoized-factorial=-\n\n")


(define tests
  (list (test (memoized-factorial 10) 3628800)  ;; тест на первый запуск
        (test (memoized-factorial 10) 3628800)  ;; тест на мемоизированный запуск
        (test (memoized-factorial 50)
              30414093201713378043612608166064768844377641568960512000000000000)
        (test (memoized-factorial 50)
              30414093201713378043612608166064768844377641568960512000000000000)))


(define **test-succeed-COOKIE** (run-tests tests))
