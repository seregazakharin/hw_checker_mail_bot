#include <stdbool.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>


extern int maxarray(void *base, size_t nel, size_t width,
		int (*compare)(void *a, void *b));


static void *memdup(const void *mem, size_t size)
{
	void *res = malloc(size);
	if (! res) {
		perror("memdup()");
		abort();
	}

	memcpy(res, mem, size);
	return res;
}


#define NELEM(arr) (sizeof(arr) / sizeof(arr[0]))


#define TEST(type, fmt, neq, cmp, input, expected) \
	{ \
		type *array = (type *) memdup(input, sizeof(input)); \
		int max_pos = maxarray(array, NELEM(input), sizeof(input[0]), cmp); \
		bool failed = false; \
		if (! (0 <= max_pos && max_pos < NELEM(input))) { \
			printf("maxarray() result must be in 0..%zu\n", NELEM(input)-1); \
			printf("Your result is %d\n", max_pos); \
			failed == true; \
		} \
		if (! failed && neq(array[max_pos], array[expected])) { \
			printf("Test for '%s' with compare '%s'\n", #input, #cmp); \
			printf("array[%d] == " fmt " isn't maximum\n", \
					max_pos, array[max_pos]); \
			printf("Maximum is array[%d] == " fmt "\n", \
					(int) (expected), array[expected]); \
			failed = true; \
		} \
		free(array); \
		if (failed) ++failed_count; \
	}


static const int input_int[] = { 3, 8, 6, 7, 1, 2, 5, 9, 4 };

static int cmp_int(void *va, void *vb)
{
	int a = *(int *)va;
	int b = *(int *)vb;
	if (a > b) return +1;
	if (a < b) return -1;
	return 0;
}

static int cmp_int_r(void *va, void *vb)
{
	return -cmp_int(va, vb);
}


const double input_double[] = { 7.7, 5.8, 3.2, 6.9, 1.1, 2.5, 9.3, 4.6, 8.4 };

static int cmp_double(void *va, void *vb)
{
	double a = *(double *)va;
	double b = *(double *)vb;
	if (a > b) return +100500;
	if (a < b) return -42;
	return 0;
}

static int cmp_double_r(void *va, void *vb)
{
	return -cmp_double(va, vb);
}


int input_big[100500];


const char input_char[43] = "The quick brown fox jumps over the lazy dog";

static int cmp_char(void *va, void *vb)
{
	char a = *(char *)va;
	char b = *(char *)vb;
	return a - b;
}

static int cmp_char_r(void *va, void *vb)
{
	return -cmp_char(va, vb);
}


const int input_one[1] = { 100500 };


struct Point {
	double x;
	double y;
};

static const struct Point input_points[] = {
	{ 11.32,  8.52 },
	{ 85.63, 59.09 },
	{ 56.32, 23.20 },
	{ 50.33, 57.82 },
	{ 59.75, 76.82 },
	{ 14.15, 11.86 },
	{ 28.71, 89.44 },
	{ 44.69, 29.72 },
	{ 26.70, 25.44 },
	{  9.17,  5.80 },
	{ 55.19,  9.21 },
	{ 92.07, 18.77 },
	{ 61.95, 91.76 },
	{ 10.46,  4.34 },
	{ 70.61,  2.20 },
};

static int cmp_point_xy(void *va, void *vb)
{
	struct Point a = *(struct Point *)va;
	struct Point b = *(struct Point *)vb;
	if (a.x > b.x) return +1;
	if (a.x < b.x) return -1;
	if (a.y > b.y) return +1;
	if (a.y < b.y) return -1;
	return 0;
}

static int cmp_point_yx(void *va, void *vb)
{
	struct Point a = *(struct Point *)va;
	struct Point b = *(struct Point *)vb;
	if (a.y > b.y) return +1;
	if (a.y < b.y) return -1;
	if (a.x > b.x) return +1;
	if (a.x < b.x) return -1;
	return 0;
}


#define NEQ(x, y) ((x) != (y))
#define MEMNEQ(x, y) (memcmp(&(x), &(y), sizeof(x)) != 0)


int main()
{
	int failed_count = 0;

	TEST(int, "%d", NEQ, cmp_int, input_int, 7);
	TEST(int, "%d", NEQ, cmp_int_r, input_int, 4);
	TEST(double, "%.1f", NEQ, cmp_double, input_double, 6);
	TEST(double, "%.1f", NEQ, cmp_double_r, input_double, 4);

	int max = 0, min = 0;
	srand(time(NULL));
	for (size_t i = 0; i < NELEM(input_big); ++i) {
		int next = rand();
		input_big[i] = next;
		if (next > input_big[max]) max = i;
		if (next < input_big[min]) min = i;
	}
	TEST(int, "%d", NEQ, cmp_int, input_big, max);
	TEST(int, "%d", NEQ, cmp_int_r, input_big, min);

	TEST(char, "'%c'", NEQ, cmp_char, input_char, 37);
	TEST(char, "'%c'", NEQ, cmp_char_r, input_char, 3);
	TEST(int, "%d", NEQ, cmp_int, input_one, 0);

	/*
	  Трюк с printf выполнен профессиональными каскадёрами!
	  Не пытайтесь повторить это самостоятельно!
	*/
#pragma GCC diagnostic push
#pragma GCC diagnostic ignored "-Wformat"
	TEST(struct Point, "(%.2f, %.2f)", MEMNEQ, cmp_point_xy, input_points, 11);
	TEST(struct Point, "(%.2f, %.2f)", MEMNEQ, cmp_point_yx, input_points, 12);
#pragma GCC diagnostic pop

	return failed_count == 0 ? EXIT_SUCCESS : EXIT_FAILURE;
}

/* vim: set sw=0 ts=4 noet: */
