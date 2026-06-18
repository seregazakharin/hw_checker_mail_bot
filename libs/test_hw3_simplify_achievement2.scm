(load "2024-ib/derivative.scm")
(load "unit-test.scm")

(display "\n-=РОБОТ-ПРОВЕРЯЛЬЩИК ПРОВЕРЯЕТ simplify=-\n\n")

(define (any xs)
  (and (not (null? xs))
       (or (car xs) (any (cdr xs)))))


(define (find-invalid expr)
  (cond ((not (pair? expr)) #f)
        ((equal? (car expr) '+)
         (if (member 0 (cdr expr))
             expr
             (any (map find-invalid (cdr expr)))))
        ((equal? (car expr) '*)
         (if (or (member 0 (cdr expr))
                 (member 1 (cdr expr)))
             expr
             (any (map find-invalid (cdr expr)))))
        (else (any (map find-invalid (cdr expr))))))


(define ie (interaction-environment))

(define-syntax simplify-test
  (syntax-rules ()
    ((simplify-test argument expected call-arg)
     (test (eval `(let ((x call-arg))
                    ,(simplify 'argument))
                 ie)
           (eval '(let ((x call-arg))
                    expected)
                 ie)))))

(define PI (* 4 (atan 1)))


(define tests
  (list (test (simplify 'x) 'x)
        (test (simplify '(* x 5)) '(* x 5))
        (test (simplify '(* 0 5)) 0)
        (test (simplify '(* x 1)) 'x)
        (test (simplify '(* x 0)) 0)
        (test (simplify '(* 1 5)) 5)
        (test (simplify '(+ x 5)) '(+ x 5))
        (test (simplify '(+ x 0)) 'x)
        (test (simplify '(+ 0 5)) 5)
        (test (find-invalid (simplify '(* (+ 2 x 0 (* 3 x 1))
                                          (+ 3 5 1 (* 1 0)))))
              #f)
        (test (find-invalid (simplify '(+ (* (+ 0 (* 1 x))
                                             (cos (* 2 x (+ 1 0))))
                                          (* (+ 1 (* 0 x))
                                             (cos (* 2 x (+ 1 x)))))))
              #f)
        (simplify-test (* (+ 3 x) (+ 0 0)) 0 5)
        (simplify-test (+ (* (- 1 (* 2 x)) (cos (* 2 x (- 1 x))))
                          (* (+ 1 (* 2 x)) (cos (* 2 x (+ 1 x)))))
                       (+ (* (- 1 (* 2 x)) (cos (* 2 x (- 1 x))))
                          (* (+ 1 (* 2 x)) (cos (* 2 x (+ 1 x)))))
                       10)
        (simplify-test (+ (* (+ 0 (* 1 x)) (cos (* 2 x (+ 1 0))))
                          (* (+ 1 (* 0 x)) (cos (* 2 x (+ 1 x)))))
                       (+ (* x (cos (* 2 x))) (cos (* 2 x (+ 1 x))))
                       10)))


(define **test-succeed-COOKIE** (run-tests tests))
