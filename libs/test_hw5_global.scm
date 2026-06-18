(load "homework5.scm")
(load "unit-test.scm")


(display "\n-=ИНТЕРПРЕТАТОР: ГЛОБАЛЬНЫЕ ПЕРЕМЕННЫЕ=-\n\n")


(define tests
  (list (test (interpret #(defvar counter 0
                           define nextnum
                               counter dup 1 + set counter
                           end
                           nextnum nextnum
                           nextnum nextnum +
                           nextnum nextnum *)
                         '())
              '(20 5 1 0))))


(define **test-succeed-COOKIE** (run-tests tests))
