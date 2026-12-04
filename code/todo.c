#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define MAX_TASKS 100
#define TITLE_LEN 80
#define DATA_FILE "tasks.dat"

typedef struct {
    char title[TITLE_LEN];
    int done;
} Task;

typedef struct {
    Task items[MAX_TASKS];
    int count;
} TaskList;

static void read_line(char *buffer, size_t size) {
    if (fgets(buffer, (int)size, stdin) == NULL) {
        buffer[0] = '\0';
        return;
    }
    buffer[strcspn(buffer, "\n")] = '\0';
}

static void save_tasks(const TaskList *list) {
    FILE *fp = fopen(DATA_FILE, "wb");
    if (fp == NULL) {
        perror("保存任务");
        return;
    }

    int ok = fwrite(&list->count, sizeof list->count, 1, fp) == 1;
    if (ok && list->count > 0) {
        ok = fwrite(list->items, sizeof(Task), (size_t)list->count, fp)
             == (size_t)list->count;
    }
    if (!ok) {
        perror("写入任务");
    }
    fclose(fp);
}

static void load_tasks(TaskList *list) {
    list->count = 0;

    FILE *fp = fopen(DATA_FILE, "rb");
    if (fp == NULL) {
        return;
    }

    int count = 0;
    if (fread(&count, sizeof count, 1, fp) != 1) {
        fclose(fp);
        return;
    }
    if (count < 0 || count > MAX_TASKS) {
        fclose(fp);
        fprintf(stderr, "数据文件损坏，已忽略。\n");
        return;
    }

    size_t read_count = fread(list->items, sizeof(Task), (size_t)count, fp);
    list->count = (int)read_count;

    for (int i = 0; i < list->count; i++) {
        list->items[i].title[TITLE_LEN - 1] = '\0';
    }
    fclose(fp);
}

static void print_tasks(const TaskList *list) {
    puts("\n== 月兔清单 ==");
    if (list->count == 0) {
        puts("还没有任务，先添加一条吧。");
        return;
    }

    for (int i = 0; i < list->count; i++) {
        printf("%2d. [%c] %s\n",
               i + 1,
               list->items[i].done ? 'x' : ' ',
               list->items[i].title);
    }
}

static void add_task(TaskList *list) {
    if (list->count >= MAX_TASKS) {
        puts("清单已经满了。");
        return;
    }

    char title[TITLE_LEN];
    printf("任务内容：");
    read_line(title, sizeof title);

    if (title[0] == '\0') {
        puts("空任务已取消。");
        return;
    }

    strncpy(list->items[list->count].title, title, TITLE_LEN - 1);
    list->items[list->count].title[TITLE_LEN - 1] = '\0';
    list->items[list->count].done = 0;
    list->count++;

    save_tasks(list);
    puts("已添加。");
}

static int read_index(const TaskList *list, const char *prompt) {
    if (list->count == 0) {
        puts("清单还是空的。");
        return -1;
    }

    char line[32];
    printf("%s", prompt);
    read_line(line, sizeof line);

    char *end = NULL;
    long value = strtol(line, &end, 10);
    if (end == line || *end != '\0' || value < 1 || value > list->count) {
        puts("编号无效。");
        return -1;
    }
    return (int)value;
}

static void toggle_task(TaskList *list) {
    int index = read_index(list, "要切换哪一条？");
    if (index < 0) {
        return;
    }

    Task *task = &list->items[index - 1];
    task->done = !task->done;

    save_tasks(list);
    printf("「%s」现在%s。\n", task->title,
           task->done ? "已完成" : "未完成");
}

static void delete_task(TaskList *list) {
    int index = read_index(list, "要删除哪一条？");
    if (index < 0) {
        return;
    }

    for (int i = index - 1; i < list->count - 1; i++) {
        list->items[i] = list->items[i + 1];
    }
    list->count--;

    save_tasks(list);
    puts("已删除。");
}

static void print_menu(void) {
    puts("\n1. 查看  2. 新增  3. 完成/取消  4. 删除  0. 退出");
}

int main(void) {
    TaskList list;
    int running = 1;

    load_tasks(&list);
    puts("欢迎来到月兔清单。数据保存在 tasks.dat。");

    while (running) {
        print_tasks(&list);
        print_menu();
        printf("选择 > ");

        char line[32];
        if (fgets(line, sizeof line, stdin) == NULL) {
            break;
        }

        int choice;
        if (sscanf(line, "%d", &choice) != 1) {
            puts("请输入数字。");
            continue;
        }

        switch (choice) {
        case 1:
            break;
        case 2:
            add_task(&list);
            break;
        case 3:
            toggle_task(&list);
            break;
        case 4:
            delete_task(&list);
            break;
        case 0:
            running = 0;
            break;
        default:
            puts("无效选择。");
            break;
        }
    }

    puts("再见，记得把任务做完。");
    return 0;
}
