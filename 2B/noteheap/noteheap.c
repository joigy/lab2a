/*
 * 实验2B - 自命题：NoteHeap
 *
 * 一个极简的笔记管理器。delete() 释放后没有把指针置空，
 * 形成 Use-After-Free：释放后仍然可以 show()/edit() 同一块内存，
 * 从而可以泄露 libc 地址并向 tcache 中注入伪造的 fd 指针。
 *
 * 编译（glibc 2.31, i386）：
 *   gcc -m32 -O0 -g -fno-pie -no-pie -fno-stack-protector -z noexecstack \
 *       -o noteheap noteheap.c
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

#define MAX_NOTES 16
#define MAX_SIZE  0x500

typedef struct {
    char *ptr;
    unsigned int size;
} Note;

static Note notes[MAX_NOTES];

static int read_int(const char *prompt) {
    char buf[16];
    int n;

    printf("%s", prompt);
    n = read(STDIN_FILENO, buf, sizeof(buf) - 1);
    if (n <= 0)
        exit(0);
    buf[n] = '\0';
    return atoi(buf);
}

static void add_note(void) {
    int idx = read_int("Index: ");
    int size;
    char *p;

    if (idx < 0 || idx >= MAX_NOTES) {
        puts("Invalid index");
        return;
    }
    if (notes[idx].ptr != NULL) {
        puts("This slot is in use");
        return;
    }

    size = read_int("Size: ");
    if (size <= 0 || size > MAX_SIZE) {
        puts("Invalid size");
        return;
    }

    p = (char *)malloc((size_t)size);
    if (p == NULL) {
        puts("malloc failed");
        return;
    }
    notes[idx].ptr = p;
    notes[idx].size = (unsigned int)size;

    printf("Data: ");
    read(STDIN_FILENO, p, (size_t)size);
    puts("Done");
}

static void delete_note(void) {
    int idx = read_int("Index: ");

    if (idx < 0 || idx >= MAX_NOTES || notes[idx].ptr == NULL) {
        puts("Invalid index");
        return;
    }

    free(notes[idx].ptr);
    /* 漏洞：没有把 notes[idx].ptr 置为 NULL，形成 UAF */
    puts("Deleted");
}

static void show_note(void) {
    int idx = read_int("Index: ");

    if (idx < 0 || idx >= MAX_NOTES || notes[idx].ptr == NULL) {
        puts("Invalid index");
        return;
    }

    printf("Content: ");
    write(STDOUT_FILENO, notes[idx].ptr, notes[idx].size);
    putchar('\n');
}

static void edit_note(void) {
    int idx = read_int("Index: ");

    if (idx < 0 || idx >= MAX_NOTES || notes[idx].ptr == NULL) {
        puts("Invalid index");
        return;
    }

    printf("Data: ");
    read(STDIN_FILENO, notes[idx].ptr, notes[idx].size);
    puts("Done");
}

static void menu(void) {
    puts("========================================");
    puts("            NoteHeap  v1.0");
    puts("========================================");
    puts(" 1. Add a note");
    puts(" 2. Delete a note");
    puts(" 3. Show a note");
    puts(" 4. Edit a note");
    puts(" 5. Exit");
    puts("========================================");
}

int main(void) {
    setvbuf(stdin, NULL, _IONBF, 0);
    setvbuf(stdout, NULL, _IONBF, 0);

    while (1) {
        int choice;

        menu();
        choice = read_int("Your choice: ");
        switch (choice) {
        case 1: add_note();    break;
        case 2: delete_note(); break;
        case 3: show_note();   break;
        case 4: edit_note();   break;
        case 5: exit(0);
        default: puts("Unknown choice"); break;
        }
    }
    return 0;
}
