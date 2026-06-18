(load "hw1-square-root.scm")
(load "unit-test.scm")


(display "\n-=РОБОТ-ПРОВЕРЯЛЬЩИК ВЫПОЛНЯЕТ ТЕСТЫ ДЛЯ square-root=-\n\n")


(define tests
  (list (test (square-equation 1 2 3) '())
        (test (square-equation 1 3 2) '(-2 -1))
        (test (square-equation 1 -2 1) '(1))))


(define **test-succeed-COOKIE** (run-tests tests))
