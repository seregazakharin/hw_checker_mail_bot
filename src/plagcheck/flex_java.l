/*
  Based on from https://docs.oracle.com/javase/specs/jls/se18/jls18.pdf
*/
%option prefix="javaflex_" never-interactive bison-locations
%option noinput nounput noyywrap


D	[0-9_]
CYRU (а|б|в|г|д|е|ё|ж|з|и|й|к|л|м|н|о|п|р|с|т|у|ф|х|ц|ч|ш|щ|ъ|ы|ь|э|ю|я)
CYRL (А|Б|В|Г|Д|Е|Ё|Ж|З|И|Й|К|Л|М|Н|О|П|Р|С|Т|У|Ф|Х|Ц|Ч|Ш|Щ|Ъ|Ы|Ь|Э|Ю|Я)
L   ([a-zA-Z_]|{CYRU}|{CYRL})
H	[a-fA-F0-9_]
E	([Ee][+-]?{D}+)
P	([Pp][+-]?{D}+)
FS	(f|F|d|D)
IS	[lL]
MULTISTRING \"\"\"(\\.|[^"]|\"[^"]|\"\"[^"])*\"\"\"

%{
#include <stdbool.h>
#include <stdio.h>
#include <stdlib.h>
#include "arrays.h"
#include "token.h"
#include "flex_java.h"


static struct Position cur;
static bool continued;


#define YY_USER_ACTION COMMON_USERACTION(javaflex)


%}

%x COMMENT

%%
"/*"                        { (void) yylval; BEGIN(COMMENT); continued = true; }
<COMMENT>[^*]*              { continued = true; }
<COMMENT>"*/"               { BEGIN(0); }
<COMMENT>"*"                { continued = true; }
<COMMENT><<EOF>>            { bad_eof(yylloc); BEGIN(0); return 0; }

"//"[^\n]*


"abstract"                  { return JAVA_ABSTRACT; }
"assert"                    { return JAVA_ASSERT; }
"boolean"                   { return JAVA_BOOLEAN; }
"break"                     { return JAVA_BREAK; }
"byte"                      { return JAVA_INT_TYPE; }
"case"                      { return JAVA_CASE; }
"catch"                     { return JAVA_CATCH; }
"char"                      { return JAVA_CHAR; }
"class"                     { return JAVA_CLASS; }
"continue"                  { return JAVA_CONTINUE; }
"default"                   { return JAVA_DEFAULT; }
"do"                        { return JAVA_DO; }
"double"                    { return JAVA_REAL_TYPE; }
"else"                      { return JAVA_ELSE; }
"enum"                      { return JAVA_ENUM; }
"extends"                   { return JAVA_EXTENDS; }
"false"                     { return JAVA_LITERAL; }
"final"                     { return JAVA_FINAL; }
"finally"                   { return JAVA_FINALLY; }
"float"                     { return JAVA_REAL_TYPE; }
"for"                       { return JAVA_FOR; }
"if"                        { return JAVA_IF; }
"implements"                { return JAVA_IMPLEMENTS; }
"import"                    { return JAVA_IMPORT; }
"instanceof"                { return JAVA_INSTANCEOF; }
"int"                       { return JAVA_INT_TYPE; }
"interface"                 { return JAVA_INTERFACE; }
"long"                      { return JAVA_INT_TYPE; }
"native"                    { return JAVA_NATIVE; }
"new"                       { return JAVA_NEW; }
"null"                      { return JAVA_LITERAL; }
"package"                   { return JAVA_IDENTIFIER; }
"private"                   { return JAVA_PRIVATE; }
"protected"                 { return JAVA_PROTECTED; }
"public"                    { return JAVA_PUBLIC; }
"return"                    { return JAVA_RETURN; }
"short"                     { return JAVA_INT_TYPE; }
"static"                    { return JAVA_STATIC; }
"strictfp"                  { return JAVA_IDENTIFIER; }
"super"                     { return JAVA_SUPER; }
"switch"                    { return JAVA_SWITCH; }
"synchronized"              { return JAVA_IDENTIFIER; }
"this"                      { return JAVA_THIS; }
"throw"                     { return JAVA_THROW; }
"throws"                    { return JAVA_THROW; }
"transient"                 { return JAVA_TRANSIENT; }
"true"                      { return JAVA_LITERAL; }
"try"                       { return JAVA_TRY; }
"void"                      { return JAVA_VOID; }
"volatile"                  { return JAVA_VOLATILE; }
"while"                     { return JAVA_WHILE; }
"_"                         { return '_'; }


{L}({L}|{D})*               { return JAVA_IDENTIFIER; }

0[xX]{H}+{IS}?              { return JAVA_CONSTANT; }
0[0-7_]*{IS}?               { return JAVA_CONSTANT; }
0[bB][01_]+{IS}?            { return JAVA_CONSTANT; }
[1-9]{D}*{IS}?              { return JAVA_CONSTANT; }
'(\\.|[^\\'\n])+'           { return JAVA_CONSTANT; }

{D}+{E}{FS}?                { return JAVA_CONSTANT; }
{D}*"."{D}+{E}?{FS}?        { return JAVA_CONSTANT; }
{D}+"."{D}*{E}?{FS}?        { return JAVA_CONSTANT; }
0[xX]{H}+{P}{FS}?           { return JAVA_CONSTANT; }
0[xX]{H}*"."{H}+{P}{FS}?    { return JAVA_CONSTANT; }
0[xX]{H}+"."{H}*{P}{FS}?    { return JAVA_CONSTANT; }


\"(\\(.|\n)|[^\\"\n])*\"    { return JAVA_STRING_LITERAL; }
{MULTISTRING}               { return JAVA_STRING_LITERAL; }
\"                          { return JAVA_STRING_LITERAL; }

"..."                       { return JAVA_ELLIPSIS; }
">>="                       { return JAVA_RIGHT_ASSIGN; }
">>>="                      { return JAVA_RIGHT_ASSIGN; }
"<<="                       { return JAVA_LEFT_ASSIGN; }
"+="                        { return JAVA_ADD_ASSIGN; }
"-="                        { return JAVA_SUB_ASSIGN; }
"*="                        { return JAVA_MUL_ASSIGN; }
"/="                        { return JAVA_DIV_ASSIGN; }
"%="                        { return JAVA_MOD_ASSIGN; }
"&="                        { return JAVA_AND_ASSIGN; }
"^="                        { return JAVA_XOR_ASSIGN; }
"|="                        { return JAVA_OR_ASSIGN; }
">>"                        { return JAVA_RIGHT_OP; }
">>>"                       { return JAVA_RIGHT_OP; }
"»"                         { return JAVA_RIGHT_OP; }
"<<"                        { return JAVA_LEFT_OP; }
"«"                         { return JAVA_LEFT_OP; }
"++"                        { return JAVA_INC_OP; }
"--"                        { return JAVA_DEC_OP; }
"->"                        { return JAVA_PTR_OP; }
"&&"                        { return JAVA_AND_OP; }
"||"                        { return JAVA_OR_OP; }
"<="                        { return JAVA_LE_OP; }
">="                        { return JAVA_GE_OP; }
"=="                        { return JAVA_EQ_OP; }
"!="                        { return JAVA_NE_OP; }
";"                         { return ';'; }
"{"                         { return '{'; }
"}"                         { return '}'; }
","                         { return ','; }
":"                         { return ':'; }
"::"                        { return JAVA_QUAD; }
"="                         { return '='; }
"("                         { return '('; }
")"                         { return ')'; }
"["                         { return '['; }
"]"                         { return ']'; }
"."                         { return '.'; }
"&"                         { return '&'; }
"!"                         { return '!'; }
"~"                         { return '~'; }
"-"                         { return '-'; }
"+"                         { return '+'; }
"*"                         { return '*'; }
"/"                         { return '/'; }
"%"                         { return '%'; }
"<"                         { return '<'; }
">"                         { return '>'; }
"^"                         { return '^'; }
"|"                         { return '|'; }
"?"                         { return '?'; }
"@"                         { return '@'; }
"#"                         { return '#'; }
\\                          { return '\\'; }

\\[\r\n]                    /* знак переноса строки игнорируем */
\xEF\xBB\xBF                /* UTF8 BOM игнорируем */
[ \t\v\n\r\f]
.                           { bad_char(yylloc, javaflex_text[0]); return JAVA_BAD; }

%%


struct Array java_load_tokens(const char *filename)
{
	cur = (struct Position) { .line = 1, .col = 1 };
	continued = false;
	return common_load_tokens(filename, &javaflex_in, javaflex_lex);
}

/* vim: set cin sw=0 ts=4 noet: */
