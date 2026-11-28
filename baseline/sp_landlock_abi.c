/* Report the kernel Landlock ABI version, for the artifact environment record. */
#include <stdio.h>
#include <sys/syscall.h>
#include <unistd.h>

int main(void)
{
    long v = syscall(444, NULL, 0, 1 /* LANDLOCK_CREATE_RULESET_VERSION */);
    if (v < 0) {
        printf("unavailable\n");
        return 1;
    }
    printf("%ld\n", v);
    return 0;
}
