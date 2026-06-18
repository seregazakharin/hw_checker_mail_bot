(load "param.scm")


(define (make-safe-environment on-error)
  (define res-env (scheme-report-environment 5))
  (for-each (lambda (procname)
              (eval `(define ,procname ,(unsafe-stub procname on-error))
                    res-env))
            unsafe-functions)
  (eval `(define load ,(safe-load on-error)) res-env)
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
  (cdr '(call-with-input-file call-with-output-file
         with-input-from-file with-output-from-file
         open-input-file open-output-file
         close-input-port close-output-port
         load transcript-on transcript-off)))


(define safe-file-names
  (list "define-struct.scm"
        "define-data.scm"))


(define (safe-load on-error)
  (lambda (filename)
    (if (member filename safe-file-names)
        (load filename)
        (begin (display "ОШИБКА: файл ")
               (display filename)
               (display " загружать запрещено.\n")
               (on-error)))))


(define (main)
  (let* ((unsafe-called #f)
         (on-unsafe-called (lambda ()
                             (set! unsafe-called #t)
                             #f))
         (e (make-safe-environment on-unsafe-called))
         (_ (eval (list load param-test) e)))
    (if unsafe-called
        (display "ОШИБКА: были попытки выбраться из песочницы.\n")
	(with-output-to-file "succeed.txt" (lambda () (if #f #f))))))


(main)
