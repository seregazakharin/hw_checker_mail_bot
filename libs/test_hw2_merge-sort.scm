(load "2024-ib/merge-sort.scm")
(load "unit-test.scm")


(display "\n-=РОБОТ-ПРОВЕРЯЛЬЩИК ВЫПОЛНЯЕТ ТЕСТЫ ДЛЯ merge-sort\n\n")


(define tests
  (list
    (test (merge-sort string<? '("quick" "brown" "fox" "jumps" "over" "the" "lazy" "dog"))
          '("brown" "dog" "fox" "jumps" "lazy" "over" "quick" "the"))
    (test (merge-sort < '(2 7 5 9 3)) '(2 3 5 7 9))
    (test (merge-sort (lambda (x y)
                        (< (abs x) (abs y)))
                      '(-4 3 4 4 0 5 1 5 -5 -2))
          '(0 1 -2 3 -4 4 4 5 5 -5))
    (test (merge-sort (lambda strs
                        (apply > (map string-length strs)))
                      '("quick" "brown" "fox" "jumps" "over" "the" "lazy" "dog"))
          '("quick" "brown" "jumps" "over" "lazy" "fox" "the" "dog"))
    (test (merge-sort < '()) '())))

(define **test-succeed-COOKIE** (run-tests tests))
