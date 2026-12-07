CC      := gcc
BUILD   := ../build
CFLAGS  := -m32 -O0 -g -fno-pie -no-pie -fno-stack-protector -fno-builtin -fcf-protection=none -mno-stackrealign -Wall
NX      := -z noexecstack
EXECSTACK := -z execstack
STATIC  := -static

.PHONY: all clean dirs

all: dirs shellcode ret2text ret2shellcode ret2syscall ret2libc1 ret2libc2 ret2libc3

dirs:
	@mkdir -p $(BUILD)

shellcode: shellcode/shell_execve.s | dirs
	as --32 $< -o $(BUILD)/shell_execve.o
	objcopy -O binary -j .text $(BUILD)/shell_execve.o $(BUILD)/shellcode.bin
	@xxd -p $(BUILD)/shellcode.bin

ret2text: ret2text/ret2text.c | dirs
	$(CC) $(CFLAGS) $(NX) -o $(BUILD)/$@ $<

ret2shellcode: ret2shellcode/ret2shellcode.c | dirs
	$(CC) $(CFLAGS) $(EXECSTACK) -o $(BUILD)/$@ $<

ret2syscall: ret2syscall/ret2syscall.c | dirs
	$(CC) $(CFLAGS) $(NX) $(STATIC) -o $(BUILD)/$@ $<

ret2libc1: ret2libc1/ret2libc1.c | dirs
	$(CC) $(CFLAGS) $(NX) -o $(BUILD)/$@ $<

ret2libc2: ret2libc2/ret2libc2.c | dirs
	$(CC) $(CFLAGS) $(NX) -o $(BUILD)/$@ $<

ret2libc3: ret2libc3/ret2libc3.c | dirs
	$(CC) $(CFLAGS) $(NX) -o $(BUILD)/$@ $<

clean:
	rm -rf $(BUILD)
