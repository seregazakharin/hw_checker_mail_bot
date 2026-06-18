(load "hw2-composition.scm")
(load "unit-test.scm")


(display "\n-=РОБОТ-ПРОВЕРЯЛЬЩИК ВЫПОЛНЯЕТ ТЕСТЫ ДЛЯ hw2-composition=-\n\n")


(define (f x) (+ x 2))
(define (g x) (* x 3))
(define (h x) (- x))


(define tests
  (list (test ((o f g h) 1) -1)
        (test ((o f g) 1)   5)
        (test ((o h) 1)     -1)
        (test ((o) 1)       1)
        (test ((o) 'hello)  'hello)))


(define **test-succeed-COOKIE** (run-tests tests))
