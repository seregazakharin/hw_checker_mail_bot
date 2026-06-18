#!/usr/bin/env racket
#lang scheme

(define (scan)
  (define next (read))
  (if (eof-object? next)
      #f
      (begin (flatten next)
             (scan))))

(define (flatten obj)
  (cond ((pair? obj) (flatten (car obj)) (flatten (cdr obj)))
        ((vector? obj) (flatten (vector->list obj)))
        ((null? obj) #| do nothing |#)
        (else (write obj) (newline))))

(scan)
