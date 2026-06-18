(load "hw4-memo-lazy.scm")
(load "unit-test.scm")


(define foo-fired 0)
(define (foo)
  (set! foo-fired (+ 1 foo-fired))
  200)


(define lazy-list #f)


(display "\n-=РОБОТ-ПРОВЕРЯЛЬЩИК ВЫПОЛНЯЕТ ТЕСТЫ ДЛЯ ЛЕНИВЫХ СПИСКОВ=-\n\n")


(define simple-tests
  (list (test
         (begin
           (set! lazy-list
                 (lazy-cons 100
                            (lazy-cons (foo)
                                       (lazy-cons (/ 1 0)
                                                  '()))))
           ;; вычисление третьего звена приводит к ошибке
           ;; но, третье звено и не должно вычисляться
           foo-fired)
         0)  ;; при создании ленивого списка второе звено не вычислялось
        (test (lazy-car lazy-list) 100)
        (test foo-fired 0)  ;; второе звено не вычислялось
        (test (lazy-car (lazy-cdr lazy-list)) 200)
        (test foo-fired 1)  ;; второе звено вычислилось
        (test (lazy-car (lazy-cdr lazy-list)) 200)
        (test foo-fired 1)  ;; второе звено повторно не вычислялось
        ))


(define **simple-tests-OK-COOKIE** (run-tests simple-tests))


(define ones (lazy-cons 1 ones))


(define head-ref-tests
  (list (test (lazy-head ones 10) '(1 1 1 1 1 1 1 1 1 1))
        (test (lazy-ref ones 100) 1)
        (test (lazy-head (lazy-cons 10 (lazy-cons 11 (lazy-cons 12 '()))) 2)
              '(10 11))
        (test (list-ref (cons 10 (cons 11 (cons 12 '()))) 0) 10)
        (test (list-ref (cons 10 (cons 11 (cons 12 '()))) 1) 11)
        (test (list-ref (cons 10 (cons 11 (cons 12 '()))) 2) 12)
        (test (lazy-ref (lazy-cons 10 (lazy-cons 11 (lazy-cons 12 '()))) 0)
              10)
        (test (lazy-ref (lazy-cons 10 (lazy-cons 11 (lazy-cons 12 '()))) 1)
              11)
        (test (lazy-ref (lazy-cons 10 (lazy-cons 11 (lazy-cons 12 '()))) 2)
              12)
        (test (lazy-head (naturals 10) 12)
              '(10 11 12 13 14 15 16 17 18 19 20 21))
        (test (lazy-ref (naturals 10) 100500) 100510)))


(define **head-ref-tests-OK-COOKIE** (run-tests head-ref-tests))


(define factorial-tests
  (list (test (lazy-factorial 10) 3628800)  ;; тест на первый запуск
        (test (lazy-factorial 10) 3628800)  ;; тест на мемоизированный запуск
        (test (lazy-factorial 50)
              30414093201713378043612608166064768844377641568960512000000000000)
        (test (lazy-factorial 50)
              30414093201713378043612608166064768844377641568960512000000000000)))


(define **factorial-tests-OK-COOKIE** (run-tests factorial-tests))


(define **test-succeed-COOKIE** (and **simple-tests-OK-COOKIE**
                                     **head-ref-tests-OK-COOKIE**
                                     **factorial-tests-OK-COOKIE**))
