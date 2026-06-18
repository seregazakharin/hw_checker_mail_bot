(load "hw2-lists.scm")
(load "unit-test.scm")


(display "\n-=РОБОТ-ПРОВЕРЯЛЬЩИК ВЫПОЛНЯЕТ ТЕСТЫ ДЛЯ hw2-lists=-\n\n")


(define tests
  (list (test (my-flatten1 '((1) 2 (3 (4 5)) 6)) '(1 2 3 4 5 6))
        (test (my-flatten1 '(1 2 (3 (4 5)) 6)) '(1 2 3 4 5 6))))


(define **test-succeed-COOKIE** (run-tests tests))
