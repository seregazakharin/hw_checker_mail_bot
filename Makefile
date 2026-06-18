CC = gcc
CFLAGS = -O3 -Wall -Werror -Wextra -std=c99 -g
BIN = bin
PLAGCHECK_BIN = $(BIN)/plagcheck
PLAGCHECK_SRC = src/plagcheck
SRC = $(wildcard $(PLAGCHECK_SRC)/*.c)
FLEXSRC = $(wildcard $(PLAGCHECK_SRC)/*.l)
OBJECTS = $(sort $(SRC:%.c=%.o) $(FLEXSRC:%.l=%.o))

GO_UTILS = go_check_api go_merge_seq_sync
GO_UTILS_BIN = $(GO_UTILS:%=bin/%)
GO_UTILS_SRC = $(GO_UTILS:%=src/%.go)

.PHONY: all

all: $(PLAGCHECK_BIN) $(GO_UTILS_BIN)

$(PLAGCHECK_BIN): $(OBJECTS)
	mkdir -p $(BIN) && $(CC) $(CFLAGS) -o $@ $+ $(LDFLAGS)

-include $(OBJECTS:%.o=%.d)

%.o: %.c
	$(CC) -MMD $(CFLAGS) $(CPPFLAGS) -c -o $@ $<

%.c: %.l
	flex -o $@ $<

bin/%: src/%/main.go
	go build -o $@ $<

.PHONY: clean

clean:
	rm -f $(PLAGCHECK_SRC)/*.[do] $(PLAGCHECK_SRC)/$(FLEXSRC:%.l=%.c)
	rm -f $(PLAGCHECK_BIN) $(GO_UTILS_BIN)
