#include <stdio.h>
#include <stdlib.h>


extern unsigned long peak(unsigned long nel,
		int (*less)(unsigned long i, unsigned long j));


static unsigned long nel;


#define CHECK_OVERFLOW(i) \
	if (i >= nel) { \
		printf("\n\n%s:%d: %s(%lu): " \
				"argument must be less count of elements (%lu)\n", \
				__FILE__, __LINE__, __func__, (i), nel); \
		exit(EXIT_FAILURE); \
	}


static int even(unsigned long i)
{
	CHECK_OVERFLOW(i);
	return i % 2 == 0;
}


static int odd(unsigned long i)
{
	CHECK_OVERFLOW(i);
	return i % 2 == 1;
}


static int const_(unsigned long i)
{
	CHECK_OVERFLOW(i);
	return 42;
}


static unsigned long parabola_top;
static long parabola_ratio;

static long parabola(unsigned long i)
{
	unsigned long d = i - parabola_top;
	return 116 - d * d / parabola_ratio;
}


static long phase;

static long sinus(unsigned long i)
{
	enum { PERIOD = 8 };
	const static long values[PERIOD] = {
		-20, -12, 0, 12, 20, 12, 0, -12,
	};
	return values[(phase + i) % 8];
}


static long rising(unsigned long i) {
	return 7 * i - 15;
}


static long falling(unsigned long i) {
	return 15 - 7 * i;
}


#define GEN_LESS(name) \
	static int less_ ## name(unsigned long i, unsigned long j) \
	{ \
		return name(i) < name(j); \
	}

GEN_LESS(even);
GEN_LESS(odd);
GEN_LESS(const_);
GEN_LESS(parabola);
GEN_LESS(sinus);
GEN_LESS(rising);
GEN_LESS(falling);


#define NELEM(arr) (sizeof(arr) / sizeof(arr[0]))


int main()
{
	long y;  /* y = f(x) */

#define TEST(expr, expected) \
	printf("Checking %s %s... ", #expr, #expected); \
	y = (expr); \
	if (y == (expected)) printf("ok\n"); \
	else { \
		printf("fail\n\t%s == %ld, %s == %ld\n", \
				#expr, y, #expected, (long) (expected)); \
		return 1; \
	}

	printf("even(x) := 1 if x is even\n           0 otherwise\n");
	nel = 1;
	TEST(even(peak(1, less_even)), 1);
	nel = 10;
	TEST(even(peak(10, less_even)), 1);

	printf("odd(x) := 1 if x is odd\n          0 otherwise\n");
	nel = 1;
	TEST(odd(peak(1, less_odd)), 0);
	nel = 2;
	TEST(odd(peak(2, less_odd)), 1);
	nel = 10;
	TEST(odd(peak(10, less_odd)), 1);

	printf("const_(x) := 42 for any x\n");
	nel = 1;
	TEST(const_(peak(1, less_const_)), 42);
	nel = 10;
	TEST(const_(peak(10, less_const_)), 42);

	printf("parabola(x) := 116 - (x - %lu)²/%ld\n",
			parabola_top, parabola_ratio);
	nel = 15;
	parabola_top = 7;
	parabola_ratio = 1;
	TEST(peak(15, less_parabola), 7);

	printf("parabola(x) := 116 - (x - %lu)²/%ld\n",
			parabola_top, parabola_ratio);
	nel = 100;
	parabola_top = 50;
	parabola_ratio = 5;
	TEST(parabola(peak(100, less_parabola)), 116);

	for (phase = 0; phase < 8; phase += 1) {
		printf("sinus(x) := sin(4·(x + phase)/PI), phase = %lu\n", phase);
		TEST(sinus(peak(100, less_sinus)), 20);
	}

	TEST(peak(10, less_rising), 9);
	TEST(peak(10, less_falling), 0);

	return 0;
}

/* vim: set sw=0 ts=4 noet: */
