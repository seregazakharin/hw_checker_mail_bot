#ifndef ARRAYS_H_INCLUDED
#define ARRAYS_H_INCLUDED

#include <stddef.h>


#define MEM(alloc) mem_impl(alloc, #alloc, __FILE__, __LINE__)

void *mem_impl(void *ptr, const char *call, const char *file, int line);


struct StrBuf {
	char *str;
	size_t len;
	size_t capacity;
};


#define STRBUF_INIT ((struct StrBuf){ .str = NULL, .len = 0, .capacity = 0 })


struct StrBuf *strbuf_append_char(struct StrBuf *buf, char ch);

struct StrBuf *strbuf_append_str(struct StrBuf *buf, const char *str);

void strbuf_destroy(struct StrBuf *buf);


struct Array {
	void *buf;
	size_t nitems;
	size_t capacity;
};


#define ARRAY_INIT ((struct Array){ .buf = NULL, .nitems = 0, .capacity = 0 })

#define ARRAY_AT(array, i, type) (((type *) (array)->buf)[i])

#define ARRAY_SIZE(array) ((array)->nitems)

#define ARRAY_RESIZE(array, new_size, type) \
	array_resize_impl(array, new_size, sizeof(type))

struct Array *array_resize_impl(struct Array *array, size_t new_size,
		size_t sizeof_item);

#define ARRAY_PUSH_BACK(array, type, item) \
	(*((type *) array_push_back_impl( \
			array, sizeof(type), __FILE__, __LINE__)) = (item))

void *array_push_back_impl(struct Array *array, size_t sizeof_item,
		const char *file, int line);

#define ARRAY_BEG(array, type) ((type *) (array)->buf)
#define ARRAY_END(array, type) ((type *) (array)->buf + (array)->nitems)
#define ARRAY_POP_BACK(array, type) \
	(*((type *) (array)->buf + --(array)->nitems))

// for (type *ARRAY_EACH(p, array, type))
#define ARRAY_EACH(p, array, type) \
	p = ARRAY_BEG(array, type); p < ARRAY_END(array, type); ++p

void array_destroy(struct Array *array);


#endif  /* ARRAYS_H_INCLUDED */

/* vim: set sw=0 ts=4 noet: */
