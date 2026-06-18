#include <stdio.h>
#include <stdlib.h>
#include <string.h>


extern int wcount(char *s);


#define MEM(p) must_be_not_null((p), #p, __FILE__, __LINE__)

static void *must_be_not_null(void *p, const char *expr,
		const char *file, int line) {
	if (p) return p;

	fprintf(stderr, "%s:%d: '%s' returns NULL\n", file, line, expr);
	abort();
}


static void *memdup(const void *mem, size_t size) {
	void *result = malloc(size);
	if (result) memcpy(result, mem, size);
	return result;
}


static char *mystrdup(const char *str) {
	return memdup(str, strlen(str) + 1);
}


#define TEST(str, expected) \
	failed += test((str), (expected), __FILE__, __LINE__)

static int test(const char *str, int expected, const char *file, int line)
{
	int failed = 0;
	char *copy = mystrdup(str);
	int result = wcount(copy);

	if (result != expected) {
		printf("%s:%d: test failed: ", file, line);
		printf("wcount(\"%s\") returns %d but expected %d\n",
				str, result, expected);
		failed = 1;
	}

	free(copy);
	return failed;
}


#define ASSERT(expr) \
	if (! (expr)) { \
		printf("%s:%d: assertion failed:\n", __FILE__, __LINE__); \
		printf("%s:%d: condition (%s) is false\n", __FILE__, __LINE__, #expr); \
		return EXIT_FAILURE; \
	}


int main()
{
	int failed = 0;

	TEST("o", 1);
	TEST("oneword", 1);
	TEST("    oneword       ", 1);
	TEST("two words", 2);
	TEST("              two           words             ", 2);
	TEST("", 0);
	TEST(" ", 0);
	TEST("  ", 0);
	TEST("   ", 0);
	TEST("                          ", 0);
	TEST("x x x x x x x x x x x x x x x x x x x x x x x x x x x x x x", 30);
	TEST(" x x x x x x x x x x x x x x x x x x x x x x x x x x x x x x ", 30);
	TEST("x x x x x x x x x x x x x x x x x x x x x x x x x x x x x x ", 30);
	TEST(" x x x x x x x x x x x x x x x x x x x x x x x x x x x x x x", 30);

	char sentence[] = "The quick brown fox; jumps over; the lazy dog";

	char *part = strtok(sentence, ";");
	TEST(part, 4);

	part = strtok(NULL, ";");
	ASSERT(part != NULL);
	TEST(part, 2);

	part = strtok(NULL, ";");
	ASSERT(part != NULL);
	TEST(part, 3);

	part = strtok(NULL, ";");
	ASSERT(part == NULL);

	char *x_100000 = malloc(200000);
	for (size_t i = 0; i < 200000; i += 2) {
		x_100000[i] = 'x';
		x_100000[i + 1] = ' ';
	}
	x_100000[199999] = '\0';

	TEST(x_100000, 100000);
	free(x_100000);

	return failed == 0 ? EXIT_SUCCESS : EXIT_FAILURE;
}

/* vim: set sw=0 ts=4 noet: */
