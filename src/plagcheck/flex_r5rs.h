#ifndef FLEX_ANSI_C99_H_INCLUDED
#define FLEX_ANSI_C99_H_INCLUDED

#include <stdbool.h>
#include "arrays.h"


enum {
	SCM_ELSE = 'a',
	SCM_ARROW = 'b',
	SCM_DEFINE = 'c',
	SCM_UNQOUTE = 'd',
	SCM_UNQUOTE_SPLICING = 'e',
	SCM_QUOTE = 'f',
	SCM_LAMBDA = 'g',
	SCM_IF = 'h',
	SCM_SET = 'i',
	SCM_BEGIN = 'j',
	SCM_COND = 'k',
	SCM_AND = 'l',
	SCM_OR = 'm',
	SCM_CASE = 'n',
	SCM_LET = 'o',
	SCM_LET_STAR = 'p',
	SCM_LETREC = 'q',
	SCM_DO = 'r',
	SCM_DELAY = 's',
	SCM_QUASIQUOTE = 't',
	SCM_IDENTIFIER = 'u',
	SCM_DOTS = 'v',
	SCM_TRUE = 'w',
	SCM_FALSE = 'x',
	SCM_NUMBER = 'y',
	SCM_CHARACTER = 'z',
	SCM_STRING = 'A',
	SCM_VECTOR = 'B',
	SCM_COMMA_AT = 'C',
	SCM_BAD = 'D',
};


#endif /* FLEX_ANSI_C99_H_INCLUDED */

/* vim: set sw=0 ts=4 noet: */
