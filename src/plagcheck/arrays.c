#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "arrays.h"


void *mem_impl(void *ptr, const char *call, const char *file, int line)
{
	if (! ptr) {
		fprintf(stderr, "%s:%d: '%s' can't allocate memory\n", file, line, call);
		abort();
	}

	return ptr;
}


#define MAX(x, y) ((x) < (y) ? (y) : (x))


struct StrBuf *strbuf_append_char(struct StrBuf *buf, char ch)
{
	if (buf->len + 1 >= buf->capacity) {
		size_t capacity = buf->capacity + MAX(buf->capacity / 2, 16);
		char *str = realloc(buf->str, capacity);

		if (! str) return NULL;

		buf->str = str;
		buf->capacity = capacity;
	}

	buf->str[buf->len] = ch;
	buf->len += 1;
	buf->str[buf->len] = '\0';
	return buf;
}


struct StrBuf *strbuf_append_str(struct StrBuf *buf, const char *str)
{
	size_t append_len = strlen(str);

	if (buf->len + append_len >= buf->capacity) {
		size_t capacity = MAX((buf->capacity * 3) / 2, buf->len + append_len + 1);
		char *str = realloc(buf->str, capacity);

		if (! str) return NULL;

		buf->str = str;
		buf->capacity = capacity;
	}

	memcpy(buf->str + buf->len, str, append_len);
	buf->len += append_len;
	buf->str[buf->len] = '\0';
	return buf;
}


void strbuf_destroy(struct StrBuf *buf)
{
	free(buf->str);
}


struct Array *array_resize_impl(struct Array *array, size_t new_size,
		size_t sizeof_item)
{
	if (new_size * sizeof_item > array->capacity) {
		size_t capacity = MAX((array->capacity * 3) / 2, new_size * sizeof_item);
		void *mem = realloc(array->buf, capacity);

		if (! mem) return NULL;

		array->buf = mem;
		array->capacity = capacity;
	}

	array->nitems = new_size;
	return array;
}


void *array_push_back_impl(struct Array *array, size_t sizeof_item,
		const char *file, int line)
{
	if (! array_resize_impl(array, array->nitems + 1, sizeof_item)) {
		mem_impl(0, "ARRAY_PUSH_BACK(...)", file, line);
	}

	return (char *) array->buf + (array->nitems - 1) * sizeof_item;
}


void array_destroy(struct Array *array)
{
	free(array->buf);
}


/* vim: set sw=0 ts=4 noet: */
