#define _POSIX_C_SOURCE 199309L
#include <ctype.h>
#include <dirent.h>
#include <errno.h>
#include <fcntl.h>
#include <getopt.h>
#include <signal.h>
#include <stdbool.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>
#include <sys/sysmacros.h>
#include <sys/types.h>
#include <time.h>
#include <unistd.h>
#include "arrays.h"
#include "plagcheck.h"
#include "token.h"


enum {
	OPT_LANG = 1,
	OPT_SEMESTER,
	OPT_STUDENT,
	OPT_TASK,
	OPT_TIME,
	OPT_CHECK,
	OPT_COMMIT,
	OPT_REPORT,
	OPT_MARK,
	OPT_COMPARE,
	OPT_TOKENS,
	OPT_QUERY,
};


static const struct option options[] = {
	{ "lang", required_argument, NULL, OPT_LANG },
	{ "semester", required_argument, NULL, OPT_SEMESTER },
	{ "student", required_argument, NULL, OPT_STUDENT },
	{ "task", required_argument, NULL, OPT_TASK },
	{ "time", required_argument, NULL, OPT_TIME },
	{ "check", no_argument, NULL, OPT_CHECK },
	{ "commit", no_argument, NULL, OPT_COMMIT },
	{ "report", required_argument, NULL, OPT_REPORT },
	{ "mark", required_argument, NULL, OPT_MARK },
	{ "compare", no_argument, NULL, OPT_COMPARE },
	{ "tokens", required_argument, NULL, OPT_TOKENS },
	{ "query", no_argument, NULL, OPT_QUERY },
	{ "help", no_argument, NULL, 'h' },
	{ NULL, 0, NULL, 0 },
};


static const char DBDIR[] = "plagdb-";

static const char *const LANG_STR[] = {
	[LANG_C] = "c",
	[LANG_SCM] = "scm",
	[LANG_GO] = "go",
	[LANG_JAVA] = "java",
	[LANG_CPP] = "cpp",
	[LANG_PLAIN] = "plain",
};


static struct Array (*TOKEN_FUNCS[])(const char *filename) = {
	[LANG_C] = c_load_tokens,
	[LANG_SCM] = scm_load_tokens,
	[LANG_GO] = go_load_tokens,
	[LANG_JAVA] = java_load_tokens,
	[LANG_CPP] = c_load_tokens,
	[LANG_PLAIN] = plain_load_tokens,
};


static const char *const LANG_PARAM_NAME[] = {
	[LANG_NONE] = NULL,
	[LANG_C] = "C",
	[LANG_SCM] = "SCHEME",
	[LANG_GO] = "GO",
	[LANG_JAVA] = "JAVA",
	[LANG_CPP] = "CPP",
	[LANG_PLAIN] = "PLAIN",
};


static inline struct Array load_tokens(const char *filename)
{
	return TOKEN_FUNCS[config.subm.lang](filename);
}


static void compare_files(const char *file_left, const char *file_right,
		FILE *report, bool *first, bool my)
{
	enum { MIN_TILE_LEN = 10 };
	struct Array left = load_tokens(file_left);
	struct Array right = load_tokens(file_right);
	size_t common_shingles = count_common_shingles(&left, &right,
			MIN_TILE_LEN);
	size_t shingle_length = MIN_TILE_LEN + 1;
	double common_shingles_right = ARRAY_SIZE(&right) - shingle_length
		? (double) common_shingles / (ARRAY_SIZE(&right) - shingle_length)
		: 0.0;
	const double SHINGLES_THRESHOLD = 5.5 / 100.0;
	if (common_shingles_right >= SHINGLES_THRESHOLD) {
		struct Array tiles = gst(&left, &right, MIN_TILE_LEN);
		if (ARRAY_SIZE(&tiles) != 0) {
			fprintf(report, "%s\n\t{\n", *first ? "" : ",");
			*first = false;

			fprintf(report, "\t\t\"my\": %s,\n", my ? "true" : "false");
			fprintf(report, "\t\t\"common_shingles\": %zu,\n", common_shingles);
			fprintf(report, "\t\t\"shingle_length\": %zu,\n", shingle_length);

#define ABOUT_FILE(side) \
			fprintf(report, "\t\t\"" #side "_file\": {\n"); \
			fprintf(report, "\t\t\t\"filename\": \"%s\",\n", file_ ## side); \
			/* EOF не считаем */ \
			fprintf(report, "\t\t\t\"length\": %zu\n", ARRAY_SIZE(&side) - 1); \
			fprintf(report, "\t\t},\n");

			ABOUT_FILE(left);
			ABOUT_FILE(right);

#undef ABOUT_FILE

			fprintf(report, "\t\t\"tiles\": [\n");

			for (struct Tile *ARRAY_EACH(t, &tiles, struct Tile)) {
				fprintf(report, "\t\t\t{\n");
				fprintf(report, "\t\t\t\t\"length\": %zu,\n", t->length);
				fprintf(report, "\t\t\t\t\"left\": ");
				print_frag(&t->left, report);
				fprintf(report, ",\n\t\t\t\t\"right\": ");
				print_frag(&t->right, report);
				fprintf(report, "\n\t\t\t}%s\n",
						t == ARRAY_END(&tiles, struct Tile) - 1 ? "" : ",");
			}

			fprintf(report, "\t\t]\n\t}");
		}

		array_destroy(&tiles);
	}

	array_destroy(&right);
	array_destroy(&left);
}


static void check_readdir_errno(const char *name)
{
	if (errno) fprintf(stderr, "Не могу прочитать папку %s: %m\n", name);
}


static volatile sig_atomic_t continue_ = true;


static void check_interrupt(int sig)
{
	(void) sig;
	continue_ = false;
}


struct Location {
	struct StrBuf path;
	DIR *dir;
	bool my;
};


#define LOCATION_INIT (struct Location) { .path = STRBUF_INIT, .dir = NULL, .my = false };


static void location_destroy(struct Location *loc)
{
	strbuf_destroy(&loc->path);
	closedir(loc->dir);
}


static void check(void)
{
	void (*old_terminate)(int) = signal(SIGTERM, check_interrupt);
	void (*old_interrupt)(int) = signal(SIGINT, check_interrupt);
	FILE *report = fopen(config.report, "w");
	if (! report) {
		fprintf(stderr, "Не удаётся открыть %s для записи: %m\n", config.report);
		exit(EXIT_FAILURE);
	}
	fprintf(report, "[");

	bool first = true;

	struct Location here = LOCATION_INIT;

	MEM(strbuf_append_str(&here.path, DBDIR));
	MEM(strbuf_append_str(&here.path, LANG_STR[config.subm.lang]));

	here.dir = opendir(here.path.str);

	if (! here.dir) {
		fprintf(stderr, "WARNING: не могу открыть папку %s: %m\n",
				here.path.str);
	} else {
		struct Array dirstack = ARRAY_INIT;
		struct dirent *entry;
		while (continue_
				&& ((errno = 0, entry = readdir(here.dir), entry != NULL)
					|| ARRAY_SIZE(&dirstack) > 0)) {
			if (entry != NULL && entry->d_name[0] == '.') continue;

			if (entry != NULL) {

				struct Location child = LOCATION_INIT;
				MEM(strbuf_append_str(&child.path, here.path.str));
				MEM(strbuf_append_char(&child.path, '/'));
				MEM(strbuf_append_str(&child.path, entry->d_name));

				child.dir = opendir(child.path.str);

				// TODO: вернуть на место после перестройки БД антиплагиата
				// child.my = here.my || strcmp(entry->d_name, config.subm.student) == 0;
				child.my = here.my || strstr(config.subm.student, entry->d_name) != NULL;
				if (child.dir != NULL) {
					ARRAY_PUSH_BACK(&dirstack, struct Location, here);
					here = child;
				} else if (errno == ENOTDIR) {
					compare_files(child.path.str, config.input, report, &first, child.my);
					strbuf_destroy(&child.path);
				} else check_readdir_errno(child.path.str);
			} else {
				check_readdir_errno(here.path.str);
				location_destroy(&here);
				here = ARRAY_POP_BACK(&dirstack, struct Location);
			}
		}

		check_readdir_errno(here.path.str);

		for (struct Location *ARRAY_EACH(loc, &dirstack, struct Location)) {
			location_destroy(loc);
		}

		array_destroy(&dirstack);
	}

	location_destroy(&here);


	fprintf(report, "\n]");
	fclose(report);
	signal(SIGINT, old_interrupt);
	signal(SIGTERM, old_terminate);
}


static void ensure_dir_exist_aux(const char *path)
{
	struct stat st;
	int res = stat(path, &st);
	if (res == 0 && S_ISDIR(st.st_mode)) return;

	res = mkdir(path, 0755);
	if (res == 0) return;

	fprintf(stderr, "Не удаётся создать папку %s: %m\n", path);
	exit(EXIT_FAILURE);
}


static void ensure_dir_exist(const char *path)
{
	size_t path_len = strlen(path);
	char path_copy[path_len + 1];
	memcpy(path_copy, path, path_len);
	path_copy[path_len] = '/';

	for (char *p = path_copy, *const lim = p + path_len; p <= lim; ++p) {
		if (*p == '/') {
			*p = '\0';
			ensure_dir_exist_aux(path_copy);
			*p = '/';
		}
	}
}


static void commit(void)
{
	struct StrBuf filename = STRBUF_INIT;
	MEM(strbuf_append_str(&filename, DBDIR));
	MEM(strbuf_append_str(&filename, LANG_STR[config.subm.lang]));
	ensure_dir_exist(filename.str);

#define ADD_DIR_SEGMENT(segment) \
	MEM(strbuf_append_char(&filename, '/')); \
	MEM(strbuf_append_str(&filename, (segment))); \
	ensure_dir_exist(filename.str);

	ADD_DIR_SEGMENT(config.subm.semester);
	ADD_DIR_SEGMENT(config.subm.task);
	ADD_DIR_SEGMENT(config.subm.student);
#undef ADD_DIR_SEGMENT

	MEM(strbuf_append_char(&filename, '/'));
	for (const char *p = config.subm.time; *p != '\0'; ++p) {
		MEM(strbuf_append_char(&filename, isdigit(*p) ? *p : '-'));
	}

	if (config.mark) {
		MEM(strbuf_append_char(&filename, '-'));
		MEM(strbuf_append_str(&filename, config.mark));
	}

	errno = 0;
	int res;
	while (res = link(config.input, filename.str),
			res == -1 && errno == EEXIST) {
		MEM(strbuf_append_char(&filename, '+'));
	}
	if (res == -1) {
		fprintf(stderr, "Не удаётся создать ссылку %s -> %s: %m\n",
				config.input, filename.str);
		exit(EXIT_FAILURE);
	} else {
		printf("Файл сохранён: %s -> %s\n", config.input, filename.str);
	}

	strbuf_destroy(&filename);
}


static void compare(void)
{
	FILE *report = fopen(config.report, "w");
	if (! report) {
		fprintf(stderr, "Не удаётся открыть %s для записи: %m\n", config.report);
		exit(EXIT_FAILURE);
	}

	bool first = true;

	fprintf(report, "[");
	compare_files(config.input, config.second_file, report, &first, false);
	fprintf(report, "\n]");
	fclose(report);
}


static void tokens(void)
{
	struct Array tokens = load_tokens(config.input);
	for (struct Token *ARRAY_EACH(t, &tokens, struct Token)) {
		print_token(t, stdout);
	}
	array_destroy(&tokens);
}


static void query(void)
{
	struct StrBuf filename = STRBUF_INIT;
	MEM(strbuf_append_str(&filename, DBDIR));
	MEM(strbuf_append_str(&filename, LANG_STR[config.subm.lang]));

#define ADD_DIR_SEGMENT(segment) \
	MEM(strbuf_append_char(&filename, '/')); \
	MEM(strbuf_append_str(&filename, (segment))); \

	ADD_DIR_SEGMENT(config.subm.semester);
	ADD_DIR_SEGMENT(config.subm.student);
	ADD_DIR_SEGMENT(config.subm.task);
#undef ADD_DIR_SEGMENT

	MEM(strbuf_append_char(&filename, '/'));
	for (const char *p = config.subm.time; *p != '\0'; ++p) {
		MEM(strbuf_append_char(&filename, isdigit(*p) ? *p : '-'));
	}

	if (config.mark) {
		MEM(strbuf_append_char(&filename, '-'));
		MEM(strbuf_append_str(&filename, config.mark));
	}

	errno = 0;
	int res;
	if (res = open(filename.str, O_RDONLY), res != -1) {
		printf("FOUND\n");
		close(res);
	} else if (res == -1 && errno == ENOENT) printf("NONE\n");
	else {
		fprintf(stderr, "Не удаётся проверить наличие файла %s: %m\n",
				filename.str);
		exit(EXIT_FAILURE);
	}

	strbuf_destroy(&filename);
}


static void parse_opts(int argc, char *argv[]);


int main(int argc, char *argv[])
{
	parse_opts(argc, argv);

	struct timespec check_start, check_end;
	switch (config.mode) {
	case MODE_CHECK:
		clock_gettime(CLOCK_REALTIME, &check_start);
		check();
		clock_gettime(CLOCK_REALTIME, &check_end);
		double duration = (check_end.tv_sec - check_start.tv_sec)
			+ 1e-9 * (check_end.tv_nsec - check_start.tv_nsec);
		printf("Продолжительность проверки на плагиат %.3f секунд\n", duration);
		break;

	case MODE_COMMIT:
		commit();
		break;

	case MODE_COMPARE:
		compare();
		break;

	case MODE_TOKENS:
		tokens();
		break;

	case MODE_QUERY:
		query();
		break;

	default:
		fprintf(stderr, "%s:%d: непредусмотренный режим %d\n",
				__FILE__, __LINE__, config.mode);
		abort();
	}

	return EXIT_SUCCESS;
}


static void usage(FILE *stream);


static void parse_opts(int argc, char *argv[])
{
	int ch;
	enum Lang l;
	while (ch = getopt_long(argc, argv, "h", options, NULL), ch != -1) {
		switch (ch) {
		case OPT_LANG:
			l = 0;
			while (l < LANG_COUNT
					&& (LANG_PARAM_NAME[l] == NULL
						|| strcmp(optarg, LANG_PARAM_NAME[l]) != 0)) {
				++l;
			}
			if (l < LANG_COUNT) config.subm.lang = l;
			else {
				fprintf(stderr, "Ошибка: опция --lang: неожиданный язык\n");
				usage(stderr);
				exit(EXIT_FAILURE);
			}
			break;

		case OPT_SEMESTER:
			config.subm.semester = optarg;
			break;

		case OPT_STUDENT:
			config.subm.student = optarg;
			break;

		case OPT_TASK:
			config.subm.task = optarg;
			break;

		case OPT_TIME:
			config.subm.time = optarg;
			break;

		case OPT_CHECK:
			config.mode = MODE_CHECK;
			break;

		case OPT_COMMIT:
			config.mode = MODE_COMMIT;
			break;

		case OPT_REPORT:
			config.report = optarg;
			break;

		case OPT_MARK:
			config.mark = optarg;
			break;

		case OPT_COMPARE:
			config.mode = MODE_COMPARE;
			break;

		case OPT_TOKENS:
			config.mode = MODE_TOKENS;
			config.input = optarg;
			break;

		case OPT_QUERY:
			config.mode = MODE_QUERY;
			break;

		case 'h':
			usage(stdout);
			exit(EXIT_SUCCESS);

		default:
			fprintf(stderr, "Ошибка в командной строке\n");
			usage(stderr);
			exit(EXIT_FAILURE);
		}
	}

#define ENSURE_SET(opt) \
	if (! opt) { \
		fprintf(stderr, "Опция %s не установлена\n", #opt); \
		exit(EXIT_FAILURE); \
	}

	switch (config.mode) {
	case MODE_NONE:
		fprintf(stderr, "Нужно указать --commit, --check или --compare\n");
		usage(stderr);
		exit(EXIT_FAILURE);

	case MODE_CHECK:
		ENSURE_SET(config.subm.lang);
		ENSURE_SET(config.subm.student);
		ENSURE_SET(config.report);

		if (optind == argc) {
			fprintf(stderr, "Нужно указать ещё и исходный файл\n");
			usage(stderr);
			exit(EXIT_FAILURE);
		} else config.input = argv[optind];
		break;

	case MODE_COMMIT:
	case MODE_QUERY:
		ENSURE_SET(config.subm.lang);
		ENSURE_SET(config.subm.semester);
		ENSURE_SET(config.subm.student);
		ENSURE_SET(config.subm.task);
		ENSURE_SET(config.subm.time);

		if (config.mode == MODE_COMMIT && optind == argc) {
			fprintf(stderr, "Нужно указать ещё и исходный файл\n");
			usage(stderr);
			exit(EXIT_FAILURE);
		} else config.input = argv[optind];
		break;

	case MODE_COMPARE:
		ENSURE_SET(config.subm.lang);
		ENSURE_SET(config.report);

		if (argc - optind < 2) {
			fprintf(stderr, "Нужно указать ещё и два файла\n");
			usage(stderr);
			exit(EXIT_FAILURE);
		} else {
			config.input = argv[optind];
			config.second_file = argv[optind + 1];
		}
		break;

	case MODE_TOKENS:
		ENSURE_SET(config.subm.lang);
		break;
	}
}


static void usage(FILE *stream) {
	fprintf(stream,
			"Использование:\n"
			"\n"
			"\tplagcheck опции... файл\n"
			"\n"
			"где опции это\n"
			"\t--lang язык\n"
			"\t--semester СЕМЕСТР\n"
			"\t--student name@student.bmstu.ru\n"
			"\t--task example.c\n"
			"\t--check\n"
			"\t--commit\n"
			"\t--report report.json\n"
			"\t--mark ПОМЕТКА вроде OK или FAIL\n"
			"\t--compare файл1 файл2\n"
			"\t--tokens файл\n"
			"\t-h, --help\n");
}

/* vim: set sw=0 ts=4 noet: */
