/*
  Based on from https://go.dev/ref/spec
*/
%option prefix="plainflex_" never-interactive bison-locations
%option noinput nounput noyywrap


D	[0-9]
CYRU (а|б|в|г|д|е|ё|ж|з|и|й|к|л|м|н|о|п|р|с|т|у|ф|х|ц|ч|ш|щ|ъ|ы|ь|э|ю|я)
CYRL (А|Б|В|Г|Д|Е|Ё|Ж|З|И|Й|К|Л|М|Н|О|П|Р|С|Т|У|Ф|Х|Ц|Ч|Ш|Щ|Ъ|Ы|Ь|Э|Ю|Я)
CYRX (ґ|Ѓ|Њ|\xD1\x9F|\xD1\xAE)
GREEKU (Α|Β|Γ|Δ|Ε|Ζ|Η|Θ|Ι|Κ|Λ|Μ|Ν|Ξ|Ο|Π|Ρ|Σ|Τ|Υ|Φ|Ψ|Χ|Ω)
GREEKL (α|β|γ|δ|ε|ζ|η|θ|ι|κ|λ|μ|ν|ξ|ο|π|ρ|σ|ς|τ|υ|φ|ψ|χ|ω)
GREEK ({GREEKU}|{GREEKL}|ϕ|𝛆|∅|⋃|·|µ|𝓔)
F8FF \xEF\xA3\xBF
LATIN_WTF1 (\xE1\xB4[\x8D-\x94]|\xC3\xA3|\xC6\x83|Ò|Ó|Ú|Ë|Í|Ô|Û|Á|{F8FF})
LATIN_WTF2 (‡|˚|¸|Ï|°|ї|І|і|ј|ѕ|є|ѓ|Ѕ|ђ|Џ|Ђ|Ў|љ|ў|ℇ|ќ|†|B)
LATIN_WTF3 (𝑟|𝑒|𝑥|𝑖|𝑙|𝑠|𝑠|𝐸|𝑚|𝑡|ℎ|𝐴|𝑆|ꪪ|𝐶|𝐻|𝑅|𝑃|𝑎|𝑄|𝑈|𝑓|กิิ|𝐵|𝑦|𝑝|𝑛|𝑇|𝑑|𝑏)
LATIN_WTF4 (𝑋|𝐼|𝑂|𝑜|𝑁|𝑤|𝐺|𝑐|𝑊|𝑣|𝑘|𝑔|𝑢|𝑀|𝐾|𝐿|𝐹|𝐷|𝜀)
HALFO \xE1\xB4\x97
HOOKL \xCA\x95
LATIN_WTF5 ({HALFO}|{HOOKL})
LATIN_WTF ({LATIN_WTF1}|{LATIN_WTF2}|{LATIN_WTF3}|{LATIN_WTF4}|{LATIN_WTF5})
ANGSTROM \xC3\x85
ALPHA ([a-zA-Z_]|{CYRU}|{CYRL}|{CYRX}|{GREEK}|{LATIN_WTF}|ඞ|{ANGSTROM})
PSEUDOGRAPHICS (│|├|─|└|╤|╨|▓|╣|╬|╡|┌|↔|¯)
EMOJI1 (🙂|✔|❌|❤|😎|🙁|🔒|⛔|㉿|🤪|⛔|💣|💀|✋|☺|👀|👉|👈|✅|😉|🥳|🤩)
EMOJI2 (🥳|🤩|⏱|😍|🌃|📂|🌠|🌟)
EMOJI ({EMOJI1}|{EMOJI2})
HRPAQMO \xE2\x9D\xAF
IEROGLYPHS (死|返|々|{HRPAQMO}|ツ|現|在|我|不|雁|雪|Ỏ̷͖͈̞|กิิ|用|洗|澡)
INTERSECT \xe2\x88\xa9
EMPTYSET \xe2\x88\x85
ELEMENT_OF \xE2\x88\x88
STAR_OPERATOR \xE2\x8B\x86
ASTERISK_OPERATOR \xE2\x88\x97
BOWTIE \xE2\x8b\x88
UNION \xE2\x88\xAA
LOGICAL_AND_OR \xE2\x88[\xA7\xA8]
DOT_OPERATOR \xE2\x8B\x85
NSOOET \xE2\x8A\xB4
OPEN_BOX \xE2\x90\xA3
SUCCEEDS \xE2\x89\xBB
MATH1 (←|→|²|³|≠|≤|≥|≡|⇔|∀|×|➜|÷|±|➜|✗|−|⇒|∞)
MATH2 ({INTERSECT}|{EMPTYSET}|{ELEMENT_OF}|{STAR_OPERATOR}|{BOWTIE})
MATH3 ({UNION}|{LOGICAL_AND_OR}|{DOT_OPERATOR}|{ASTERISK_OPERATOR})
MATH4 ({NSOOET}|{OPEN_BOX}|{SUCCEEDS})
MATH ({MATH1}|{MATH2}|{MATH3}|{MATH4})
COMBINING_TILDE_BREVE \xCC[\x83\x86]
ARABIC_QUESTION_MARK \xD8\x9F
/* не точка с запятой, а GREEK QUESTION MARK */
/* не запятая, а SINGLE LOW-9 QUOTATION MARK */
HYPHEN \xE2\x80\x90
NBHYPHEN \xE2\x80\x91
LRDARROW \xE2\x9F\xB9
HORBAR \xE2\x80\x95
PUNCT1 (§|•|{COMBINING_TILDE_BREVE}|;|©|●|{ARABIC_QUESTION_MARK}|®|‚|™)
PUNCT2 ({HYPHEN}|{NBHYPHEN}|{LRDARROW}|{HORBAR})
PUNCT ({PUNCT1}|{PUNCT2})
HANGUL1 \xE3\x88\x97
/* не крышка, а MODIFIER LETTER CIRCUMFLEX ACCENT */
L1   ({ALPHA}|{PSEUDOGRAPHICS}|{EMOJI}|—|–|{MATH}|{PUNCT}|ˆ|{HANGUL1})
L2   ({IEROGLYPHS})
L    ({L1}|{L2})
NBSP " "
/*
  THREE-PER-EM SPACE, FOUR-PER-EM SPACE, SIX-PER-EM SPACES
  встречается в формулах
*/
TPMSP \xE2\x80\x84
FPMSP \xE2\x80\x85
SPMSP \xE2\x80\x86
HAIRSP \xE2\x80\x8A
EM_QUAD \xE2\x80\x81
NNBSP \xE2\x80\xAF
HANGUL_FILLER \xE3\x85\xA4
EM_SPACE \xE2\x80\x83
IDEOGRAPHIC_SPACE \xE3\x80\x80
LINE_SEP \xE2\x80\xA8
SPACES1 ([ \t\v\r\f\n]|{NBSP}|{TPMSP}|{FPMSP}|{HAIRSP}|{EM_QUAD}|{NNBSP})
SPACES2 ({SPMSP}|{HANGUL_FILLER}|{EM_SPACE}|{IDEOGRAPHIC_SPACE}|{LINE_SEP})
SPACES ({SPACES1}|{SPACES2})
PRIMES \xE2\x80\xB2|\xE2\x80\xB3
QUOTES (['"]|{PRIMES}|«|»|„|“|”|‘|’|‹|›)
RUBLE \xE2\x82\xBD
CURRENCY (€|{RUBLE}|£|¥|₣|\xE2\x82[\xA0-\xBF]|¢)
REPLACEMENT_CHARACTER \xEF\xBF\xBD

%{
#include <stdbool.h>
#include <stdio.h>
#include <stdlib.h>
#include "arrays.h"
#include "token.h"
#include "flex_plain.h"


static struct Position cur;
static bool continued;


#define YY_USER_ACTION COMMON_USERACTION(plainflex)


%}

%%
{SPACES}
\xEF\xBB\xBF                /* UTF8 BOM игнорируем */

{D}+                        { (void) yylval; return PLAIN_NUMBER; }
({L}|{D})({L}|{D}|-)*       { return PLAIN_WORD; }
{QUOTES}                    { return '"'; }
{CURRENCY}                  { return '$'; }
[\x21-\x7E]                 { return plainflex_text[0]; }
"…"                         { return '.'; }
"№"                         { return PLAIN_NUMBER_SIGN; }
{REPLACEMENT_CHARACTER}     { return '?'; }

.                           {
                            	bad_char(yylloc, plainflex_text[0]);
                            	return PLAIN_BAD;
                            }

%%


struct Array plain_load_tokens(const char *filename)
{
	cur = (struct Position) { .line = 1, .col = 1 };
	continued = false;
	return common_load_tokens(filename, &plainflex_in, plainflex_lex);
}

/* vim: set cin sw=0 ts=4 noet: */
