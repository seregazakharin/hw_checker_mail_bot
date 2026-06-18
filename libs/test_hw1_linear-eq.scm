(load "2024-ib/linear-eq.scm")
(load "unit-test.scm")


(display "\n-=РОБОТ-ПРОВЕРЯЛЬЩИК ВЫПОЛНЯЕТ ТЕСТЫ ДЛЯ linear-equation=-\n\n")


(define tests
  (list (test (linear-equation 9 8 3 3 25 9) '(1 2))
        (test (linear-equation 1 8 2 2 36 16) '(4 4))
        (test (linear-equation 3 4 6 8 30 60) '())
        (test (linear-equation 3 4 6 8 30 30) '())))


(define **test-succeed-COOKIE** (run-tests tests))
