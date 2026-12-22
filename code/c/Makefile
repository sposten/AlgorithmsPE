CC ?= cc
CFLAGS = -std=c17 -O2 -Wall -Wextra

all: bin/memory bin/libscan.so

bin/memory: memory.c
	@mkdir -p bin
	$(CC) $(CFLAGS) memory.c -o $@

bin/libscan.so: scan.c
	@mkdir -p bin
	$(CC) $(CFLAGS) -shared -fPIC scan.c -o $@

clean:
	rm -rf bin

.PHONY: all clean
