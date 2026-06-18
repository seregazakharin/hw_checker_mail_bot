#ifndef PLAGCHECK_H_INCLUDED
#define PLAGCHECK_H_INCLUDED


enum Lang {
	LANG_NONE,
	LANG_C,
	LANG_SCM,
	LANG_GO,
	LANG_JAVA,
	LANG_CPP,
	LANG_PLAIN,
	LANG_COUNT,
};


struct Submission {
	enum Lang lang;
	const char *semester;
	const char *student;
	const char *task;
	const char *time;
};


enum Mode {
	MODE_NONE,
	MODE_CHECK,
	MODE_COMMIT,
	MODE_COMPARE,
	MODE_TOKENS,
	MODE_QUERY,
};


struct Config {
	enum Mode mode;
	struct Submission subm;
	const char *report;
	const char *input;
	const char *mark;
	const char *second_file;
};

struct Config config;


#endif /* PLAGCHECK_H_INCLUDED */

/* vim: set sw=0 ts=4 noet: */
