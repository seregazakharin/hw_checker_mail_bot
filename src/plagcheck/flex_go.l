/*
  Based on from https://go.dev/ref/spec
*/
%option prefix="goflex_" never-interactive bison-locations
%option noinput nounput noyywrap


D	[0-9_]
CYRL (а|б|в|г|д|е|ё|ж|з|и|й|к|л|м|н|о|п|р|с|т|у|ф|х|ц|ч|ш|щ|ъ|ы|ь|э|ю|я)
CYRU (А|Б|В|Г|Д|Е|Ё|Ж|З|И|Й|К|Л|М|Н|О|П|Р|С|Т|У|Ф|Х|Ц|Ч|Ш|Щ|Ъ|Ы|Ь|Э|Ю|Я)
GREEKU (Α|Β|Γ|Δ|Ε|Ζ|Η|Θ|Ι|Κ|Λ|Μ|Ν|Ξ|Ο|Π|Ρ|Σ|Τ|Υ|Φ|Ψ|Χ|Ω)
GREEKL (α|β|γ|δ|ε|ζ|η|θ|ι|κ|λ|μ|ν|ξ|ο|π|ρ|σ|ς|τ|υ|φ|ψ|χ|ω)
GREEK ({GREEKU}|{GREEKL}|ϕ)
L   ([a-zA-Z_]|{CYRU}|{CYRL}|{GREEK})
H	[a-fA-F0-9_]
E	([Ee][+-]?{D}+)
P	([Pp][+-]?{D}+)

%{
#include <stdbool.h>
#include <stdio.h>
#include <stdlib.h>
#include "arrays.h"
#include "token.h"
#include "flex_go.h"


static struct Position cur;
static bool continued;
static bool newline_as_semicolon;
static bool implicit_semicolon;


#define YY_USER_ACTION \
	{ \
		newline_as_semicolon = implicit_semicolon; \
		implicit_semicolon = false; \
		COMMON_USERACTION(goflex) \
	}


%}

%x COMMENT

%%
"/*"                        { (void) yylval; BEGIN(COMMENT); continued = true; }
<COMMENT>[^*]*              { continued = true; }
<COMMENT>"*/"               { BEGIN(0); }
<COMMENT>"*"                { continued = true; }
<COMMENT><<EOF>>            { bad_eof(yylloc); BEGIN(0); return 0; }

"//"[^\n]*


"break"                     { return GO_BREAK; implicit_semicolon = true; }
"case"                      { return GO_CASE; }
"chan"                      { return GO_CHAN; }
"const"                     { return GO_CONST; }
"continue"                  { return GO_CONTINUE; implicit_semicolon = true; }
"default"                   { return GO_DEFAULT; }
"defer"                     { return GO_DEFER; }
"else"                      { return GO_ELSE; }
"fallthrough"               { return GO_FALLTHROUGH; implicit_semicolon = true; }
"for"                       { return GO_FOR; }
"func"                      { return GO_FUNC; }
"go"                        { return GO_GO; }
"goto"                      { return GO_GOTO; }
"if"                        { return GO_IF; }
"import"                    { return GO_IMPORT; }
"interface"                 { return GO_INTERFACE; }
"map"                       { return GO_MAP; }
"package"                   { return GO_PACKAGE; }
"range"                     { return GO_RANGE; }
"return"                    { return GO_RETURN; implicit_semicolon = true; }
"select"                    { return GO_SELECT; }
"struct"                    { return GO_STRUCT; }
"switch"                    { return GO_SWITCH; }
"type"                      { return GO_TYPE; }
"var"                       { return GO_VAR; }

{L}({L}|{D})*               { return GO_IDENTIFIER; implicit_semicolon = true; }

0[xX]{H}+i?                 { return GO_CONSTANT; implicit_semicolon = true; }
0[oO][0-7_]*i?              { return GO_CONSTANT; implicit_semicolon = true; }
-?[0-9]{D}*i?               { return GO_CONSTANT; implicit_semicolon = true; }
0[bB][01_]*i?               { return GO_CONSTANT; implicit_semicolon = true; }
L?'(\\.|[^\\'\n])+'         { return GO_CONSTANT; implicit_semicolon = true; }

-?{D}+{E}i?                 { return GO_CONSTANT; implicit_semicolon = true; }
-?{D}*"."{D}+{E}?i?         { return GO_CONSTANT; implicit_semicolon = true; }
-?{D}+"."{D}*{E}?i?         { return GO_CONSTANT; implicit_semicolon = true; }
0[xX]{H}+{P}i?              { return GO_CONSTANT; implicit_semicolon = true; }
0[xX]{H}*"."{H}+{P}i?       { return GO_CONSTANT; implicit_semicolon = true; }
0[xX]{H}+"."{H}*{P}i?       { return GO_CONSTANT; implicit_semicolon = true; }


\"(\\(.|\n)|[^\\"\n])*\"    { return GO_STRING_LITERAL; }
`[^`]*`                     { return GO_STRING_LITERAL; }
["`]                        { return GO_STRING_LITERAL; }

"..."                       { return GO_ELLIPSIS; }
">>="                       { return GO_RIGHT_ASSIGN; }
"<<="                       { return GO_LEFT_ASSIGN; }
"+="                        { return GO_ADD_ASSIGN; }
"-="                        { return GO_SUB_ASSIGN; }
"*="                        { return GO_MUL_ASSIGN; }
"/="                        { return GO_DIV_ASSIGN; }
"%="                        { return GO_MOD_ASSIGN; }
"&="                        { return GO_AND_ASSIGN; }
"^="                        { return GO_XOR_ASSIGN; }
"|="                        { return GO_OR_ASSIGN; }
">>"                        { return GO_RIGHT_OP; }
"»"                         { return GO_RIGHT_OP; }
"<<"                        { return GO_LEFT_OP; }
"«"                         { return GO_LEFT_OP; }
"++"                        { return GO_INC_OP; implicit_semicolon = true; }
"--"                        { return GO_DEC_OP; implicit_semicolon = true; }
"<-"                        { return GO_PUT_OP; }
"&&"                        { return GO_AND_OP; }
"||"                        { return GO_OR_OP; }
"&^"                        { return GO_BIT_CLEAR_OP; }
"&^="                       { return GO_BIT_CLEAR_ASSING; }
"<="                        { return GO_LE_OP; }
">="                        { return GO_GE_OP; }
"=="                        { return GO_EQ_OP; }
"!="                        { return GO_NE_OP; }
":="                        { return GO_DEF_ASSING; }
";"                         { return ';'; }
"{"                         { return '{'; }
"}"                         { return '}'; implicit_semicolon = true; }
","                         { return ','; }
":"                         { return ':'; }
"="                         { return '='; }
"("                         { return '('; }
")"                         { return ')'; implicit_semicolon = true; }
"["                         { return '['; }
"]"                         { return ']'; implicit_semicolon = true; }
"."                         { return '.'; }
"&"                         { return '&'; }
"!"                         { return '!'; }
"~"                         { return '~'; }
"-"                         { return '-'; }
"—"                         { return '-'; }
"+"                         { return '+'; }
"*"                         { return '*'; }
"/"                         { return '/'; }
"%"                         { return '%'; }
"<"                         { return '<'; }
">"                         { return '>'; }
"^"                         { return '^'; }
"|"                         { return '|'; }
"@"                         { return '@'; }
"?"                         { return '?'; }
"#"                         { return '#'; }

[\n]                        { if (newline_as_semicolon) return ';'; }

\xEF\xBB\xBF                /* UTF8 BOM игнорируем */
[ \t\v\r\f]
.                           { bad_char(yylloc, goflex_text[0]); return GO_BAD; }

%%


struct Array go_load_tokens(const char *filename)
{
	cur = (struct Position) { .line = 1, .col = 1 };
	continued = false;
	newline_as_semicolon = false;
	implicit_semicolon = false;
	return common_load_tokens(filename, &goflex_in, goflex_lex);
}

/* vim: set cin sw=0 ts=4 noet: */
