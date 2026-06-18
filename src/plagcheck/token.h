#ifndef TOKEN_H_INCLUDED
#define TOKEN_H_INCLUDED

#include <stdio.h>
#include "arrays.h"


struct Position {
	int line, col;
};


struct Fragment {
	struct Position starting, following;
};


struct Token {
	char tag;
	struct Fragment coords;
};


struct Tile {
	size_t length;
	struct Fragment left, right;
};


void print_pos(struct Position *pos, FILE *stream);
void print_frag(struct Fragment *coords, FILE *stream);
void print_token(struct Token *token, FILE *stream);


struct StrBuf string_for_tokens(struct Array *tokens);

size_t count_common_shingles(struct Array *tokens_left,
		struct Array *tokens_right, size_t min_tile_len);


struct Array gst(struct Array *tokens_left, struct Array *tokens_right,
		size_t min_tile_len);


// flex_ansi_c99.l
struct Array c_load_tokens(const char *filename);


// flex_r5rs.l
struct Array scm_load_tokens(const char *filename);


// flex_go.l
struct Array go_load_tokens(const char *filename);


// flex_java.l
struct Array java_load_tokens(const char *filename);


// flex_plain.l
struct Array plain_load_tokens(const char *filename);


// definition for flex
typedef struct YYSTYPE {} YYSTYPE;
typedef struct Fragment YYLTYPE;


#define COMMON_USERACTION(prefix) \
	{ \
		if (! continued) yylloc->starting = cur; \
		continued = false; \
		\
		if (strcmp("\xEF\xBB\xBF", prefix##_text) != 0) { \
			for (int i = 0; i < prefix##_leng; ++i) { \
				if (prefix##_text[i] == '\n') { \
					++cur.line; \
					cur.col = 1; \
				} else ++cur.col; \
			} \
		} \
		\
		yylloc->following = cur; \
	}

void bad_char(YYLTYPE *yylloc, char ch);
void bad_eof(YYLTYPE *yylloc);
struct Array common_load_tokens(const char *filename,
		FILE **flex_in,
		int flex_func(YYSTYPE *, YYLTYPE *));


#endif /* TOKEN_H_INCLUDED */

/* vim: set sw=0 ts=4 noet: */
