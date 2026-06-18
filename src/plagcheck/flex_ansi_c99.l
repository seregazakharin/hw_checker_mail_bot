/*
  Based on from http://www.quut.com/c/ANSI-C-grammar-l-1999.html
*/
%option prefix="cflex_" never-interactive bison-locations
%option noinput nounput noyywrap


D	[0-9']
CYRL (а|б|в|г|д|е|ё|ж|з|и|й|к|л|м|н|о|п|р|с|т|у|ф|х|ц|ч|ш|щ|ъ|ы|ь|э|ю|я)
CYRU (А|Б|В|Г|Д|Е|Ё|Ж|З|И|Й|К|Л|М|Н|О|П|Р|С|Т|У|Ф|Х|Ц|Ч|Ш|Щ|Ъ|Ы|Ь|Э|Ю|Я)
GREEKU (Α|Β|Γ|Δ|Ε|Ζ|Η|Θ|Ι|Κ|Λ|Μ|Ν|Ξ|Ο|Π|Ρ|Σ|Τ|Υ|Φ|Ψ|Χ|Ω)
GREEKL (α|β|γ|δ|ε|ζ|η|θ|ι|κ|λ|μ|ν|ξ|ο|π|ρ|σ|ς|τ|υ|φ|ψ|χ|ω)
GREEK ({GREEKU}|{GREEKL}|ϕ)
SPEC (°|¤|¬|№|¶)
L   ([a-zA-Z_]|{CYRU}|{CYRL}|{GREEK}|{SPEC})
H	[a-fA-F0-9']
E	([Ee][+-]?{D}+)
P	([Pp][+-]?{D}+)
FS	(f|F|l|L)
IS	((u|U)|(u|U)?(l|L|ll|LL)|(l|L|ll|LL)(u|U))
NBSP " "
/* ZERO WIDTH SPACE */
ZWSP \xe2\x80\x8b
Q (["]|“|”|„|“)
IDENTIFIER {L}({L}|[0-9])*

%{
#include <stdbool.h>
#include <stdio.h>
#include <stdlib.h>
#include "arrays.h"
#include "token.h"
#include "flex_ansi_c99.h"


static struct Position cur;
static bool continued;


#define YY_USER_ACTION COMMON_USERACTION(cflex)


%}

%x COMMENT

%%
"/*"                        { (void) yylval; BEGIN(COMMENT); continued = true; }
<COMMENT>[^*]*              { continued = true; }
<COMMENT>"*/"               { BEGIN(0); }
<COMMENT>"*"                { continued = true; }
<COMMENT><<EOF>>            { BEGIN(0); return 0; }

"//"[^\n]*


"and"                       { return C_AND_OP; }
"auto"                      { return C_AUTO; }
"_Bool"|"bool"              { return C_BOOL; }
"break"                     { return C_BREAK; }
"case"                      { return C_CASE; }
"char"                      { return C_INT; }
"const int"                 { return C_INT; }
"const char"                { return C_INT; }
"const"                     { return C_CONST; }
"continue"                  { return C_CONTINUE; }
"default"                   { return C_DEFAULT; }
"do"                        { return C_DO; }
"double"                    { return C_DOUBLE; }
"else"                      { return C_ELSE; }
"enum"                      { return C_ENUM; }
"extern"                    { return C_EXTERN; }
"float"                     { return C_FLOAT; }
"for"                       { return C_FOR; }
"goto"                      { return C_GOTO; }
"if"                        { return C_IF; }
"inline"                    { return C_INLINE; }
"int"                       { return C_INT; }
"int8_t"                    { return C_INT; }
"int16_t"                   { return C_INT; }
"int32_t"                   { return C_INT; }
"int64_t"                   { return C_INT; }
"long"                      { return C_INT; }
"long int"                  { return C_INT; }
"long long"                 { return C_INT; }
"long long int"             { return C_INT; }
"ll"                        { return C_INT; }
"lu"                        { return C_INT; }
"llg"                       { return C_INT; }
"llu"                       { return C_INT; }
"or"                        { return C_OR_OP; }
"not"                       { return '!'; }
"register"                  { return C_REGISTER; }
"restrict"                  { return C_RESTRICT; }
"return"                    { return C_RETURN; }
"short"                     { return C_INT; }
"signed"                    { return C_INT; }
"sizeof"                    { return C_SIZEOF; }
"static"                    { return C_STATIC; }
"struct"                    { return C_STRUCT; }
"class"                     { return C_STRUCT; }
"size_t"                    { return C_INT; }
"switch"                    { return C_SWITCH; }
"typedef"                   { return C_TYPEDEF; }
"union"                     { return C_UNION; }
"unsigned int"              { return C_INT; }
"unsigned long long"        { return C_INT; }
"unsigned long"             { return C_INT; }
"unsigned"                  { return C_INT; }
"uint8_t"                   { return C_INT; }
"uint16_t"                  { return C_INT; }
"uint32_t"                  { return C_INT; }
"uint64_t"                  { return C_INT; }
"ul"                        { return C_INT; }
"ull"                       { return C_INT; }
"ullg"                      { return C_INT; }
"void"                      { return C_VOID; }
"volatile"                  { return C_VOLATILE; }
"while"                     { return C_WHILE; }

"true"                      { return C_CONSTANT; }
"false"                     { return C_CONSTANT; }
"YES"                       { return C_CONSTANT; }
"NO"                        { return C_CONSTANT; }
"NULL"                      { return C_CONSTANT; }

"std::"{IDENTIFIER}         { return C_IDENTIFIER; }
{IDENTIFIER}                { return C_IDENTIFIER; }

"++"[ ]*{IDENTIFIER}        { return C_INC_VAR; }
{IDENTIFIER}[ ]*"++"        { return C_INC_VAR; }
"--"[ ]*{IDENTIFIER}        { return C_DEC_VAR; }
{IDENTIFIER}[ ]*"--"        { return C_DEC_VAR; }

{IDENTIFIER}"->"            { return C_PTR_FIELD; }
"(*"{IDENTIFIER}")."        { return C_PTR_FIELD; }

0[xX]{H}+{IS}?              { return C_CONSTANT; }
0[0-7']*{IS}?               { return C_CONSTANT; }
[1-9]{D}*{IS}?              { return C_CONSTANT; }
L?'(\\.|[^\\'\n])+'         { return C_CONSTANT; }

[0-9]{D}*{E}{FS}?           { return C_CONSTANT; }
([0-9]{D}*)?"."{D}+{E}?{FS}? { return C_CONSTANT; }
[0-9]{D}*"."{D}*{E}?{FS}?   { return C_CONSTANT; }
0[xX]{H}+{P}{FS}?           { return C_CONSTANT; }
0[xX]{H}*"."{H}+{P}{FS}?    { return C_CONSTANT; }
0[xX]{H}+"."{H}*{P}{FS}?    { return C_CONSTANT; }


L?{Q}(\\(.|\n)|[^\\"\n])*{Q} { return C_STRING_LITERAL; }

"..."                       { return C_ELLIPSIS; }
">>="                       { return C_RIGHT_ASSIGN; }
"<<="                       { return C_LEFT_ASSIGN; }
"+="                        { return C_ADD_ASSIGN; }
"-="                        { return C_SUB_ASSIGN; }
"*="                        { return C_MUL_ASSIGN; }
"/="                        { return C_DIV_ASSIGN; }
"%="                        { return C_MOD_ASSIGN; }
"&="                        { return C_AND_ASSIGN; }
"^="                        { return C_XOR_ASSIGN; }
"|="                        { return C_OR_ASSIGN; }
">>"                        { return C_RIGHT_OP; }
"»"                         { return C_RIGHT_OP; }
"<<"                        { return C_LEFT_OP; }
"«"                         { return C_LEFT_OP; }
"++"                        { return C_INC_OP; }
"--"                        { return C_DEC_OP; }
"->"                        { return C_PTR_OP; }
"&&"                        { return C_AND_OP; }
"||"                        { return C_OR_OP; }
"<="                        { return C_LE_OP; }
">="                        { return C_GE_OP; }
"=="                        { return C_EQ_OP; }
"!="                        { return C_NE_OP; }
";"                         { return ';'; }
("{"|"<%")                  { return '{'; }
("}"|"%>")                  { return '}'; }
","                         { return ','; }
":"                         { return ':'; }
"="                         { return '='; }
"("                         { return '('; }
")"                         { return ')'; }
("["|"<:")                  { return '['; }
("]"|":>")                  { return ']'; }
"."                         { return '.'; }
"&"                         { return '&'; }
"!"                         { return '!'; }
"~"                         { return '~'; }
"-"                         { return '-'; }
"−"                         { return '-'; } /* HYPHEN-MINUS */
"–"                         { return '-'; } /* EN DASH */
"—"                         { return '-'; } /* EM DASH */
"+"                         { return '+'; }
"*"                         { return '*'; }
"/"                         { return '/'; }
"%"                         { return '%'; }
"\xE2\x84\x85"              { return '%'; }
"<"                         { return '<'; }
">"                         { return '>'; }
"^"                         { return '^'; }
"|"                         { return '|'; }
"?"                         { return '?'; }
"@"                         { return '@'; }
"\\"                        { return '\\'; }
['`]|{Q}                    { return C_UNPAIRED_QUOTE; }

#include[ \t]*\<[^>]*\>     { return C_INCLUDE; }
#include[ \t]*\"[^\"]*\"    { return C_INCLUDE; }
#                           { return '#'; }

\\[\r\n]                    /* знак переноса строки игнорируем */
\xEF\xBB\xBF                /* UTF8 BOM игнорируем */
[ \t\v\n\r\f\x94]|{NBSP}|{ZWSP}|[\x01\x10]

.                           { bad_char(yylloc, cflex_text[0]); return C_BAD; }

%%


struct Array c_load_tokens(const char *filename)
{
	cur = (struct Position) { .line = 1, .col = 1 };
	continued = false;
	return common_load_tokens(filename, &cflex_in, cflex_lex);
}

/* vim: set cin sw=0 ts=4 noet: */
