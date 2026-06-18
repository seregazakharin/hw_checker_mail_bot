(load "hw2-strings.scm")
(load "unit-test.scm")


(display "\n-=РОБОТ-ПРОВЕРЯЛЬЩИК ВЫПОЛНЯЕТ ТЕСТЫ ДЛЯ hw2-strings=-\n\n")


(define tests
  (list (test (string-trim-left  "\t\tabc def")   "abc def")
        (test (string-trim-right "abc def\t")     "abc def")
        (test (string-trim       "\t abc def \n") "abc def")

        (test (string-prefix? "abc" "abcdef")  #t)
        (test (string-prefix? "bcd" "abcdef")  #f)
        (test (string-prefix? "abcdef" "abc")  #f)
        (test (string-prefix? "" "abc")        #t)
        (test (string-prefix? "" "")           #t)
        (test (string-prefix? "abc" "")        #f)

        (test (string-suffix? "def" "abcdef")  #t)
        (test (string-suffix? "bcd" "abcdef")  #f)
        (test (string-suffix? "" "abcdef")     #t)
        (test (string-suffix? "" "")           #t)
        (test (string-suffix? "abcdef" "")     #f)

        (test (string-infix? "def" "abcdefgh") #t)
        (test (string-infix? "abc" "abcdefgh") #t)
        (test (string-infix? "fgh" "abcdefgh") #t)
        (test (string-infix? "ijk" "abcdefgh") #f)
        (test (string-infix? "bcd" "abc")      #f)
        (test (string-infix? "aab" "aaaabaaa") #t)
        (test (string-infix? "" "abc")         #t)
        (test (string-infix? "" "")            #t)
        (test (string-infix? "abc" "")         #f)

        (test (string-split "x;y;z" ";")       '("x" "y" "z"))
        (test (string-split "x-->y-->z" "-->") '("x" "y" "z"))))


(define **test-succeed-COOKIE** (run-tests tests))
