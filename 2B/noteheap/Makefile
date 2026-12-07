CC     := gcc
CFLAGS := -m32 -O0 -g -fno-pie -no-pie -fno-stack-protector -fcf-protection=none -mno-stackrealign -z noexecstack -Wall

all: noteheap

noteheap: noteheap.c
	$(CC) $(CFLAGS) -o $@ $<

clean:
	rm -f noteheap
