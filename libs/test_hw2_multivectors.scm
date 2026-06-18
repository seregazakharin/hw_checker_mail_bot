(load "hw2-multivectors.scm")
(load "unit-test.scm")


(display "\n-=РОБОТ-ПРОВЕРЯЛЬЩИК ВЫПОЛНЯЕТ ТЕСТЫ ДЛЯ hw2-multivectors=-\n\n")


(define tests
  (list (test (let* ((m (make-multi-vector '(11 12 9 16))))
                (multi-vector? m))
              #t)

        (test (let* ((m #(1 2 3 4 5)))
                (multi-vector? m))
              #f)

        (test (let* ((m '(1 2 3 4 5)))
                (multi-vector? m))
              #f)

        (test (let* ((m (make-multi-vector '(11 12 9 16)))
                     (_ (multi-vector-set! m '(10 7 6 12) 'test)))
                (multi-vector-ref m '(10 7 6 12)))
              'test)

        ; Индексы '(1 2 1 1) и '(2 1 1 1) — разные индексы
        (test (let* ((m (make-multi-vector '(11 12 9 16)))
                     (_ (multi-vector-set! m '(1 2 1 1) 'X))
                     (_ (multi-vector-set! m '(2 1 1 1) 'Y))
                     (x (multi-vector-ref m '(1 2 1 1)))  ; ⇒ X
                     (y (multi-vector-ref m '(2 1 1 1)))) ; ⇒ Y
                (list x y))
              '(X Y))

        (test (let* ((m (make-multi-vector '(5 5 5 5)))
                     (_ (multi-vector-set! m '(1 2 1 1) 'X))
                     (_ (multi-vector-set! m '(2 1 1 1) 'Y))
                     (x (multi-vector-ref m '(1 2 1 1)))  ; ⇒ X
                     (y (multi-vector-ref m '(2 1 1 1)))) ; ⇒ Y
                (list x y))
              '(X Y))

        (test (let* ((m (make-multi-vector '(10 10)))
                     (_ (multi-vector-set! m '(2 6) 'X))
                     (_ (multi-vector-set! m '(3 4) 'Y))
                     (x (multi-vector-ref m '(2 6)))  ; ⇒ X
                     (y (multi-vector-ref m '(3 4)))) ; ⇒ Y
                (list x y))
              '(X Y))

        (test (let* ((m (make-multi-vector '(3 5 7) -1)))
                (multi-vector-ref m '(0 0 0)))
              -1)))


(define **test-succeed-COOKIE** (run-tests tests))
