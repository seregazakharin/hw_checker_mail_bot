(define-syntax trace
  (syntax-rules ()
    ((trace expr)
     (begin (write 'expr)
	    (display " => ")
	    (let ((val expr))
	      (write val)
	      (newline)
	      val)))))
