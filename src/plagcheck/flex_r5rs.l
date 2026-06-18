/*
  Based on r5rs.pdf
*/
%option prefix="scmflex_" never-interactive bison-locations
%option noinput nounput noyywrap


DIGIT [0-9]
CYRU (а|б|в|г|д|е|ё|ж|з|и|й|к|л|м|н|о|п|р|с|т|у|ф|х|ц|ч|ш|щ|ъ|ы|ь|э|ю|я)
CYRL (А|Б|В|Г|Д|Е|Ё|Ж|З|И|Й|К|Л|М|Н|О|П|Р|С|Т|У|Ф|Х|Ц|Ч|Ш|Щ|Ъ|Ы|Ь|Э|Ю|Я)
GREEKU (Α|Β|Γ|Δ|Ε|Ζ|Η|Θ|Ι|Κ|Λ|Μ|Ν|Ξ|Ο|Π|Ρ|Σ|Τ|Υ|Φ|Ψ|Χ|Ω)
GREEKL (α|β|γ|δ|ε|ζ|η|θ|ι|κ|λ|μ|ν|ξ|ο|π|ρ|σ|ς|τ|υ|φ|ψ|χ|ω)
GREEK ({GREEKU}|{GREEKL}|ϕ|𝛆|µ)
LETTERX (№|’|–|—|−|­|→|☺|∅|⋃|·)
LETTER ([a-zA-Z]|{CYRU}|{CYRL}|{GREEK}|{LETTERX})
SPEC_INITIAL [!$%&*/:<=>?^_~]
INITIAL ({LETTER}|{SPEC_INITIAL})
SPEC_SUBSEQUENT [-+.@]
SUBSEQUENT ({INITIAL}|{DIGIT}|{SPEC_SUBSEQUENT})
IDENTIFIER ({INITIAL}{SUBSEQUENT}*)

UTF8_1 [\x00-\x7F]
UTF8_2 [\xC0-\xDF][\x80-\xBF]
UTF8_3 [\xE0-\xEF][\x80-\xBF][\x80-\xBF]
UTF8_4 [\xF0-\xF7][\x80-\xBF][\x80-\xBF][\x80-\xBF]
UTF8   {UTF8_1}|{UTF8_2}|{UTF8_3}|{UTF8_4}
CHARACTER #\\({UTF8}|{LETTER}+)

STRING_LITERAL \"(\\(.|\n)|[^\\"\n])*\"

DIGIT16 [a-fA-F0-9]
DIGIT10 [0-9]
DIGIT8  [0-7]
DIGIT2  [01]

RADIX16 #[xX]
RADIX10 (#[dD])?
RADIX8  #[oO]
RADIX2  #[bB]

EXACTNESS (#[iIeE])?
SIGN [-+]?
EXPONENT_MARKER [eEsSfFdDlL]
SUFFIX (({EXPONENT_MARKER}{SIGN}{DIGIT10}+)?)

PREFIX16 ({RADIX16}{EXACTNESS}|{EXACTNESS}{RADIX16})
PREFIX10 ({RADIX10}{EXACTNESS}|{EXACTNESS}{RADIX10})
PREFIX8  ({RADIX8}{EXACTNESS}|{EXACTNESS}{RADIX8})
PREFIX2  ({RADIX2}{EXACTNESS}|{EXACTNESS}{RADIX2})

UINTEGER16 ({DIGIT16}+#*)
UINTEGER10 ({DIGIT10}+#*)
UINTEGER8  ({DIGIT8}+#*)
UINTEGER2  ({DIGIT2}+#*)

DECIMAL1 ({UINTEGER10}{SUFFIX})
DECIMAL2 ("."{DIGIT10}+#*{SUFFIX})
DECIMAL3 ({DIGIT10}+"."{DIGIT10}*#*{SUFFIX})
DECIMAL4 ({DIGIT10}+#+"."#*{SUFFIX})
DECIMAL  ({DECIMAL1}|{DECIMAL2}|{DECIMAL3}|{DECIMAL4})

UREAL16 ({UINTEGER16}|{UINTEGER16}[/]{UINTEGER16})
UREAL10 ({UINTEGER10}|{UINTEGER10}[/]{UINTEGER10}|{DECIMAL})
UREAL8  ({UINTEGER8}|{UINTEGER8}[/]{UINTEGER8})
UREAL2  ({UINTEGER2}|{UINTEGER2}[/]{UINTEGER2})

REAL16 ({SIGN}{UREAL16})
REAL10 ({SIGN}{UREAL10})
REAL8  ({SIGN}{UREAL8})
REAL2  ({SIGN}{UREAL2})

COMPLEX16 ({REAL16}(@{REAL16})?|{REAL16}[-+]{REAL16}?[iI]|[-+]{UREAL16}?[iI])
COMPLEX10 ({REAL10}(@{REAL10})?|{REAL10}[-+]{REAL10}?[iI]|[-+]{UREAL10}?[iI])
COMPLEX8  ({REAL8}(@{REAL8})?|{REAL8}[-+]{REAL8}?[iI]|[-+]{UREAL8}?[iI])
COMPLEX2  ({REAL2}(@{REAL2})?|{REAL2}[-+]{REAL2}?[iI]|[-+]{UREAL2}?[iI])

NUMBER16 ({PREFIX16}{COMPLEX16})
NUMBER10 ({PREFIX10}{COMPLEX10})
NUMBER8  ({PREFIX8}{COMPLEX8})
NUMBER2  ({PREFIX2}{COMPLEX2})

NUMBER ({NUMBER16}|{NUMBER10}|{NUMBER8}|{NUMBER2})


%{
#include <stdbool.h>
#include <stdio.h>
#include <stdlib.h>
#include "arrays.h"
#include "token.h"
#include "flex_r5rs.h"


static struct Position cur;
static bool continued;


#define YY_USER_ACTION COMMON_USERACTION(scmflex)


%}

%x COMMENT

%%
"#|"                    { (void) yylval; BEGIN(COMMENT); continued = true; }
<COMMENT>[^|]*          { continued = true; }
<COMMENT>"|#"           { BEGIN(0); }
<COMMENT>"|"            { continued = true; }
<COMMENT><<EOF>>        { bad_eof(yylloc); return 0; }

";"[^\n]*


"else"                  { return SCM_ELSE; }
"=>"                    { return SCM_ARROW; }
"define"                { return SCM_DEFINE; }
"unquote"               { return SCM_UNQOUTE; }
"unquote-splicing"      { return SCM_UNQUOTE_SPLICING; }

"quote"                 { return SCM_QUOTE; }
"lambda"                { return SCM_LAMBDA; }
"if"                    { return SCM_IF; }
"set!"                  { return SCM_SET; }
"begin"                 { return SCM_BEGIN; }
"cond"                  { return SCM_COND; }
"and"                   { return SCM_AND; }
"or"                    { return SCM_OR; }
"case"                  { return SCM_CASE; }
"let"                   { return SCM_LET; }
"let*"                  { return SCM_LET; }
"letrec"                { return SCM_LET; }
"do"                    { return SCM_DO; }
"delay"                 { return SCM_DELAY; }
"quasiquote"            { return SCM_QUASIQUOTE; }

"+"|"-"                 { return SCM_IDENTIFIER; }
"..."                   { return SCM_DOTS; }
{IDENTIFIER}            { return SCM_IDENTIFIER; }
\\.                     { return SCM_IDENTIFIER; }

"#t"                    { return SCM_TRUE; }
"#f"                    { return SCM_FALSE; }

{NUMBER}                { return SCM_NUMBER; }

{CHARACTER}             { return SCM_CHARACTER; }
{STRING_LITERAL}        { return SCM_STRING; }

"("                     { return '('; }
")"                     { return ')'; }
"["                     { return '['; }
"]"                     { return ']'; }
"{"                     { return '{'; }
"}"                     { return '}'; }
"#("                    { return SCM_VECTOR; }
"'"                     { return '\''; }
"`"                     { return '`'; }
","                     { return ','; }
",@"                    { return SCM_COMMA_AT; }
[.]                     { return '.'; }
"#"|\x00|"|"            { return '#'; }
"@"                     { return '@'; }

\xEF\xBB\xBF                /* UTF8 BOM игнорируем */
[ \t\v\n\r\f]
.                           { bad_char(yylloc, scmflex_text[0]); return SCM_BAD; }

%%


struct Array scm_load_tokens(const char *filename)
{
	cur = (struct Position) { .line = 1, .col = 1 };
	continued = false;
	return common_load_tokens(filename, &scmflex_in, scmflex_lex);
}

/* vim: set cin sw=0 ts=4 noet: */
