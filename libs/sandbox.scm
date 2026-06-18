(load "param.scm")


(define succeed-var
  (string->symbol (string-append "**test-succeed-" param-cookie "**")))


(define (make-safe-environment on-error)
  (define res-env (scheme-report-environment 5))
  (for-each (lambda (procname)
              (eval `(define ,procname ,(unsafe-stub procname on-error))
                    res-env))
            unsafe-functions)
  (eval `(define load ,(safe-load on-error)) res-env)
  (eval `(define ,succeed-var #f) res-env)
  (eval `(define scheme-report-environment
           ,(lambda (n)
              (interaction-environment)))
        res-env)
  (eval `(define-syntax use-syntax
           (syntax-rules ()
             ((use-syntax _)
              (display
               "(use-syntax …) боту не нужно, но он умеет его игнорировать.\n"))))
        res-env)
  (eval `(define-syntax #%require
           (syntax-rules ()
             ((#%require . _)
              (display
               "(#%require …) боту не нужно, но он умеет его игнорировать.\n"))))
        res-env)
  res-env)


(define (unsafe-stub procname on-error)
  (lambda args
    (display "ОШИБКА: вызов функции ")
    (display procname)
    (display " запрещён.\n")
    (on-error)))


(define unsafe-functions
  (cdr '(x call-with-input-file call-with-output-file
           with-input-from-file with-output-from-file
           open-input-file open-output-file
           close-input-port close-output-port
           load transcript-on transcript-off
           )))


(define safe-file-names
  (list "hw1-day-of-week.scm"
        "hw1-square-root.scm"
        "hw1-gcd-lcm.scm"
        "hw2-lists.scm"
        "hw2-sets.scm"
        "hw2-strings.scm"
        "hw2-composition.scm"
        "hw2-multivectors.scm"
        "hw2-ltr-achieve.scm"
        "homework3.scm"
        "hw4-memo-lazy.scm"
        "hw4-read-words.scm"
        "hw4-struct.scm"
        "hw4-data.scm"
        "homework5.scm"
        "homework6.scm"
        "unit-test.scm"
        "trace.scm"
        "2024-ib/derivative.scm"
        "2024-ib/linear-eq.scm"
        "2024-ib/lists.scm"
        "2024-ib/merge-sort.scm"
        "expected-output.scm"))


(define (list-prefix? needle haystack)
  (or (null? needle)
      (and (not (null? haystack))
           (equal? (car needle) (car haystack))
           (list-prefix? (cdr needle) (cdr haystack)))))


(define (list-infix? needle haystack)
  (or (list-prefix? needle haystack)
      (list-infix? needle (cdr haystack))))


(define (string-infix? needle haystack)
  (list-infix? (string->list needle) (string->list haystack)))


(define (safe-load on-error)
  (lambda (filename)
    (if (member filename safe-file-names)
        (load filename)
        (if (or (and (string-infix? "unit" filename)
                     (string-infix? "test" filename))
                (equal? filename "unit-teest.scm"))
            (load "unit-test.scm")
            (begin (display "ОШИБКА: файл ")
                   (display filename)
                   (display " загружать запрещено.\n")
                   (on-error))))))


(define (main)
  (let* ((unsafe-called #f)
         (on-unsafe-called (lambda ()
                             (set! unsafe-called #t)
                             #f))
         (e (make-safe-environment on-unsafe-called))
         (_ (eval (list load param-test) e)))
    (if unsafe-called
        (display "ОШИБКА: были попытки выбраться из песочницы.\n")
        (let ((res (eval succeed-var e)))
          (and res (with-output-to-file "succeed.txt" (lambda () #f)))))))


(main)
