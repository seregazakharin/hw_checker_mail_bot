#include <stdbool.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>


extern char *fibstr(int n);


static bool is_fibstr_rec(const char *str, int prev, int cur);

static bool is_fibstr(const char *str, int n)
{
	size_t len = strlen(str);

	int prev = 0, cur = 1;
	for (int i = 1; i < n; ++i)
	{
		int next = prev + cur;
		prev = cur;
		cur = next;
	}

	if (len != cur) {
		printf("Длина строки должна быть равна %d, "
				"числу Фибоначчи № %d\n", cur, n);
		printf("Длина строки \"%s\" равна %lu\n", str, len);
		return false;
	}

	if (len == 1 && (str[0] == 'a' || str[0] == 'b')) return true;
	if (len == 2 && strcmp(str, "ab") == 0) return true;

	return is_fibstr_rec(str, prev, cur);
}


static bool is_fibstr_rec(const char *str, int prev, int cur)
{
	int prevprev = cur - prev;
	return (cur == 2)
		|| (memcmp(str, str + prev, prevprev) == 0
				&& is_fibstr_rec(str + prevprev, prevprev, prev));
}


static void test(int n, const char *file, int line)
{
	printf("Тест fibstr(%d)...\n", n);
	char *str = fibstr(n);

	if (n == 1 && strcmp(str, "a") != 0) {
		printf("%s:%d: fibstr(%d) должна быть \"a\", у Вас \"%s\"\n",
				file, line, n, str);
		exit(EXIT_FAILURE);
	}

	if (n == 2 && strcmp(str, "b") != 0) {
		printf("%s:%d: fibstr(%d) должна быть \"b\", у Вас \"%s\"\n",
				file, line, n, str);
		exit(EXIT_FAILURE);
	}

	if (n % 2 == 0 && str[0] != 'b') {
		printf("Чётные строки должны начинаться на 'b'\n");
		exit(EXIT_FAILURE);
	}

	if (n % 2 == 1 && str[0] != 'a') {
		printf("Нечётные строки должны начинаться на 'a'\n");
		exit(EXIT_FAILURE);
	}

	size_t a = 0, b = 0;
	for (const char *p = str; *p != '\0'; ++p) {
		if (*p == 'a') ++a;
		else if (*p == 'b') ++b;
		else {
			printf("Строка Фибоначчи должна состоять только из знаков 'a' и 'b'\n");
			printf("В Вашей строке присутствует знак '%c'\n", *p);
			exit(EXIT_FAILURE);
		}
	}

	if ((a == 0 && b != 1) || (a != 1 && b == 0)) {
		printf("В строках длиннее 2 должны быть и 'a', и 'b'\n");
		exit(EXIT_FAILURE);
	}

	if (! is_fibstr(str, n)) {
		printf("%s:%d: fibstr(%d): "
				"строка \"%s\" не является строкой Фибоначчи № %d\n",
				file, line, n, str, n);
		exit(EXIT_FAILURE);
	}
	free(str);
}


#define TEST(n) test((n), __FILE__, __LINE__)


int main()
{
	TEST(1);
	TEST(2);
	TEST(3);
	TEST(4);
	TEST(5);
	TEST(10);
	TEST(15);
	TEST(30);

	return EXIT_SUCCESS;
}

/* vim: set sw=0 ts=4 noet: */
