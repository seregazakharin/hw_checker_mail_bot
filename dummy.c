#include <assert.h>
#include <stdio.h>
#include <stdlib.h>

int main(int argc, char *argv[]) {
	free(malloc(100));
	putc(getc(stdin), stdout);
	printf("Hello!\n");
	assert(argc < 100);
	return 0;
}
