#include <assert.h>
#include <stdbool.h>
#include <stddef.h>
#include <stdlib.h>
#include <string.h>
#include "token.h"

enum { MAX_ERRORS = 10 };


void print_pos(struct Position *pos, FILE *stream)
{
	fprintf(stream, "{ \"line\": %d, \"col\": %d }", pos->line, pos->col);
}


void print_frag(struct Fragment *coords, FILE *stream)
{
	fprintf(stream, "{ \"starting\": ");
	print_pos(&coords->starting, stream);
	fprintf(stream, ", \"following\": ");
	print_pos(&coords->following, stream);
	fprintf(stream, " }");
}


void print_token(struct Token *token, FILE *stream)
{
	fprintf(stream, "%c ", token->tag);
	print_frag(&token->coords, stream);
	fprintf(stream, "\n");
}


struct StrBuf string_for_tokens(struct Array *tokens)
{
	struct StrBuf string = STRBUF_INIT;
	for (struct Token *ARRAY_EACH(t, tokens, struct Token)) {
		MEM(strbuf_append_char(&string, t->tag));
	}
	return string;
}


static struct Array prepare_shingles(struct StrBuf tags, size_t min_tile_len)
{
	struct Array shingles = ARRAY_INIT;
	assert(tags.len > 0);
	for (size_t i = 0; tags.len - i - 1 > min_tile_len; ++i) {
		assert(strlen(tags.str + i) > min_tile_len);
		ARRAY_PUSH_BACK(&shingles, char *, tags.str + i);
	}

	for (ptrdiff_t k = min_tile_len + 1; k >= 0; --k) {
		size_t counts[256] = { 0 };
		for (char **ARRAY_EACH(shingle, &shingles, char *)) {
			unsigned char key = (*shingle)[k];
			++counts[key];
		}

		for (size_t i = 1; i < 256; ++i) {
			counts[i] += counts[i - 1];
		}

		struct Array new = ARRAY_INIT;
		MEM(ARRAY_RESIZE(&new, shingles.nitems, char *));

		for (ptrdiff_t i = shingles.nitems - 1; i >= 0; --i) {
			char *shingle = ARRAY_AT(&shingles, i, char *);
			unsigned char key = shingle[k];
			ARRAY_AT(&new, --counts[key], char *) = shingle;
		}
		array_destroy(&shingles);
		shingles = new;
	}
	return shingles;
}


size_t count_common_shingles(struct Array *tokens_left,
		struct Array *tokens_right, size_t min_tile_len)
{
	assert(min_tile_len > 0);

	struct StrBuf left_tags = string_for_tokens(tokens_left);
	struct StrBuf right_tags = string_for_tokens(tokens_right);
	struct Array left = prepare_shingles(left_tags, min_tile_len);
	struct Array right = prepare_shingles(right_tags, min_tile_len);

	size_t count = 0;
	for (size_t i = 0, j = 0; i < left.nitems && j < right.nitems; /* пусто */) {
		char *left_shingle = ARRAY_AT(&left, i, char *);
		char *right_shingle = ARRAY_AT(&right, j, char *);
		int comp = strncmp(left_shingle, right_shingle, min_tile_len + 1);
		if (comp <= 0) ++i;
		if (comp >= 0) ++j;
		if (comp == 0) ++count;
	}

	array_destroy(&right);
	array_destroy(&left);
	strbuf_destroy(&right_tags);
	strbuf_destroy(&left_tags);

	return count;
}


static size_t common_prefix_len(const char *s, const char *t)
{
	size_t res = 0;
	while (s[res] && t[res] && s[res] == t[res]) ++res;
	return res;
}


struct TileRaw {
	size_t length, left, right;
};


static signed compare_tile(struct TileRaw *left, struct TileRaw *right)
{
	if (left->length < right->length) return -1;
	else if (left->length > right->length) return +1;
	/* Для плиток равной длины приоритет имеет с лексикографически
	 * меньшей парой координат (left, right).
	 */
	else if (left->left < right->left) return +1;
	else if (left->left > right->left) return -1;
	else if (left->right < right->right) return +1;
	else if (left->right > right->right) return -1;
	else return 0;
}


static void prepare_hash(int hashes[], struct StrBuf *tags,
		size_t min_tile_len, char placeholder)
{
	const int Q = 113;
	int Q_power = 1;
	int cur_hash = 0;
#define STR_AT(i) ((i) < tags->len ? tags->str[i] : '\0')
#define OR_ELSE(a, b) ((a) ? (a) : (b))
	for (size_t i = 0; i < min_tile_len; ++i) {
			cur_hash = cur_hash * Q + OR_ELSE(STR_AT(i), placeholder);
			Q_power *= Q;
	}

	for (size_t i = 0; i < tags->len; ++i) {
		hashes[i] = cur_hash;
		cur_hash = cur_hash * Q
			- OR_ELSE(tags->str[i], placeholder) * Q_power
			+ OR_ELSE(STR_AT(i + min_tile_len), placeholder);
	}
#undef OR_ELSE
#undef STR_AT
}


static bool find_max_tile(struct TileRaw *maxtile,
		struct StrBuf *left, struct StrBuf *right, size_t min_tile_len)
{
	*maxtile = (struct TileRaw){ .length = 0 };
	int hash_left[left->len];
	int hash_right[right->len];
	prepare_hash(hash_left, left, min_tile_len, '\1');
	prepare_hash(hash_right, right, min_tile_len, '\2');

	/* Сравниваем left->str[i] и right->str[i + offset].
	 *
	 * Перекрытия:
	 *   • с минимальным смещением — left->str[left->len - 1] и right->str[0],
	 *   • с максимальным — left->str[0] и right->str[right->len - 1],
	 * отсюда границы для смещения:
	 */
	ptrdiff_t min_offset = -(ptrdiff_t) left->len - 1;
	ptrdiff_t max_offset = +(ptrdiff_t) right->len - 1;
	for (ptrdiff_t offset = min_offset; offset <= max_offset; ++offset) {
		/* Если смещение отрицательное, то индекс right->str[…] должен начинаться
		 * нуля, а значит, i — начинаться с -offset, иначе начинаем с нуля
		 */
		ptrdiff_t start_index = offset < 0 ? -offset : 0;
		/* Индекс и должен быть меньше left->len, и величина i + offset должна
		 * быть меньше right->len. Из второго условия — i меньше right->len - offset.
		 */
		ptrdiff_t limit_index = (ptrdiff_t) right->len - offset;
		if (limit_index > (ptrdiff_t) left->len) limit_index = left->len;

		ptrdiff_t i = start_index;
		while (i + (ptrdiff_t) maxtile->length < limit_index) {
			struct TileRaw tile = { .left = i, .right = i + offset };
			char cleft = left->str[tile.left];
			char cright = right->str[tile.right];
			if (hash_left[tile.left] != hash_right[tile.right]
					|| cleft != cright || cleft == '\0') {
				i += 1;
			} else {
				tile.length =
					common_prefix_len(
						left->str + tile.left,
						right->str + tile.right);
				if (compare_tile(maxtile, &tile) < 0) *maxtile = tile;
				i += tile.length + 1;
			}
		}
	}

	return maxtile->length > min_tile_len;
}


static struct Fragment tile_frag(struct Array *tokens, size_t start, size_t len)
{
	size_t last = start + len - 1;
	return (struct Fragment) {
		.starting = ARRAY_AT(tokens, start, struct Token).coords.starting,
		.following = ARRAY_AT(tokens, last, struct Token).coords.following,
	};
}


struct Array gst(struct Array *tokens_left, struct Array *tokens_right,
		size_t min_tile_len)
{
	assert(min_tile_len > 0);

	struct Array tiles = ARRAY_INIT;

	struct StrBuf left = string_for_tokens(tokens_left);
	struct StrBuf right = string_for_tokens(tokens_right);

	struct TileRaw raw;
	while (find_max_tile(&raw, &left, &right, min_tile_len)) {
		memset(left.str + raw.left, '\0', raw.length);
		memset(right.str + raw.right, '\0', raw.length);

		struct Tile max_tile = {
			.length = raw.length,
			.left = tile_frag(tokens_left, raw.left, raw.length),
			.right = tile_frag(tokens_right, raw.right, raw.length),
		};

		ARRAY_PUSH_BACK(&tiles, struct Tile, max_tile);
	}

	strbuf_destroy(&right);
	strbuf_destroy(&left);

	return tiles;
}


static int nerrors = 0;
static char bad_char_buf[MAX_ERRORS + 1] = "";


#define many_errors() (nerrors > MAX_ERRORS)


static void inc_nerrors(void)
{
	if (++nerrors == MAX_ERRORS) {
		fprintf(stderr, "Too many errors, following errors are skipped.\n");
	}
}


void bad_char(YYLTYPE *yylloc, char ch)
{
	if (many_errors()) return;
	struct Position cur = yylloc->starting;
	if (' ' <= ch && ch < 127) {
		fprintf(stderr, "(%d, %d): bad character '%c'\n",
				cur.line, cur.col, ch);
	} else {
		fprintf(stderr, "(%d, %d): bad character '\\x%02x'\n",
				cur.line, cur.col, (unsigned char) ch);
	}
	bad_char_buf[nerrors] = ch;
	inc_nerrors();
}


void bad_eof(YYLTYPE *yylloc)
{
	if (many_errors()) return;
	struct Position cur = yylloc->starting;
	fprintf(stderr, "(%d, %d): unexpected EOF\n", cur.line, cur.col);
	inc_nerrors();
}


struct Array common_load_tokens(const char *filename,
		FILE **flex_in,
		int flex_func(YYSTYPE *, YYLTYPE *))
{
	nerrors = 0;
	struct Array tokens = ARRAY_INIT;
	FILE *fin = fopen(filename, "r");
	if (! fin) {
		fprintf(stderr, "Can't open file '%s'\n", filename);
		exit(EXIT_FAILURE);
	}

	*flex_in = fin;

	struct Token token;
	do {
		struct YYSTYPE dummy;
		token.tag = flex_func(&dummy, &token.coords);
		ARRAY_PUSH_BACK(&tokens, struct Token, token);
	} while (token.tag != 0);

	fclose(fin);

	if (nerrors > 0) {
		fprintf(stderr, "errors in file %s\n", filename);
		bad_char_buf[nerrors] = '\0';
		fprintf(stderr, "bad chars in file: %s\n", bad_char_buf);
	}
	return tokens;
}

/* vim: set sw=0 ts=4 noet: */
