#include <stdio.h>
#include <unistd.h>

struct guest {
    char name[32];
    int vip;
};

int main(void) {
    struct guest guest = {0};
    char flag[64] = {0};

    setvbuf(stdout, NULL, _IONBF, 0);
    printf("Name for the guest list: ");
    if (read(STDIN_FILENO, guest.name, sizeof guest) <= 0)
        return 1;

    if (guest.vip) {
        FILE *file = fopen("/app/flag.txt", "r");
        if (file == NULL || fgets(flag, sizeof flag, file) == NULL) {
            puts("The flag is missing. Tell an organizer.");
            return 1;
        }
        printf("Right this way. %s\n", flag);
    } else {
        puts("You are not on the VIP list.");
    }
    return 0;
}
