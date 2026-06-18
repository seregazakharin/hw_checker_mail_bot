(load "hw2-ltr-achieve.scm")
(load "unit-test.scm")


(display "\n-=РОБОТ-ПРОВЕРЯЛЬЩИК ВЫПОЛНЯЕТ ТЕСТЫ ДЛЯ ltr-achieve=-\n\n")


(define tests
  (list (test (list-trim-right '(#\a #\b #\space #\space
				 #\c #\d #\newline #\space #\e
                                 #\space #\newline #\tab #\return))
              '(#\a #\b #\space #\space
		#\c #\d #\newline #\space #\e))))


(define **test-succeed-COOKIE** (run-tests tests))
