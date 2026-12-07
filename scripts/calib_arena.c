/* 标定 32 位 glibc 2.31 中 unsorted bin fd 相对 libc 基址的偏移 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

int main(void) {
    void *a = malloc(0x500);
    void *b = malloc(0x20);
    unsigned int leak;
    unsigned long base = 0;
    FILE *f;
    char line[512];

    (void)b;
    free(a);
    leak = *(unsigned int *)a;

    f = fopen("/proc/self/maps", "r");
    while (f && fgets(line, sizeof(line), f)) {
        unsigned long s, e;
        char perms[8], path[256] = "";
        if (sscanf(line, "%lx-%lx %7s %*s %*s %*s %255[^\n]", &s, &e, perms, path) >= 3) {
            if (strstr(path, "libc")) { base = s; break; }
        }
    }
    if (f) fclose(f);
    printf("leak = %#x\n", leak);
    printf("libc_base = %#lx\n", base);
    printf("offset = %#lx\n", (unsigned long)leak - base);
    return 0;
}
