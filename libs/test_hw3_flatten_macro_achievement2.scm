(load "2024-ib/derivative.scm")
(load "unit-test.scm")

(display "\n-=РОБОТ-ПРОВЕРЯЛЬЩИК ПРОВЕРЯЕТ МАКРОС flatten=-\n\n")

(define (f x y z)
  (flatten (((+ x) 3 (4 y) (((z)))) (7 y x 8))))  ;; (+ x 3 4 y z 7 y x 8)


(define tests
  (list (test (f 1 1 1) 27)
        (test (let ((a 5)
                    (b 7)
                    (c 1))
                (flatten ((* (((a) (b)) c))))) ;; (* a b c)
              35)
        (test (flatten (((string #\a) #\b (#\c #\d)) #\e)) "abcde")
        (test (flatten (string #\a (#\b) #\c ((#\d)) #\e)) "abcde")
        (test (flatten (((if ((#t) 100) (500))))) 100)
        (test (flatten ((if #f) ((100) (500)))) 500)
        (test ((flatten ((lambda) (x) (x))) 1 2 3) '(1 2 3))))


(define **test-succeed-COOKIE** (run-tests tests))
