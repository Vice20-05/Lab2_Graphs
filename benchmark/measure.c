// measure <program> [args...]
// Runs the program and afterwards prints its peak memory:  MEASURE maxrss_kb=<n>
//
// Why not measure from Python directly: a child started by Python begins as a
// copy of the Python process (~20 MB) and the kernel's peak-memory counter keeps
// that, so small programs would all look like 20 MB. This helper is tiny, so the
// program it starts begins from ~1 MB and the number is the program's own.
#include <stdio.h>
#include <sys/resource.h>
#include <sys/wait.h>
#include <unistd.h>

int main(int argc, char* argv[]) {
    if (argc < 2) {
        fprintf(stderr, "usage: measure <program> [args...]\n");
        return 2;
    }
    fflush(stdout);
    pid_t pid = fork();
    if (pid == 0) {
        execvp(argv[1], argv + 1);
        perror("exec");
        _exit(127);
    }
    int status;
    struct rusage usage;
    if (wait4(pid, &status, 0, &usage) < 0) {
        perror("wait4");
        return 2;
    }
    printf("MEASURE maxrss_kb=%ld\n", usage.ru_maxrss);   // kilobytes on Linux
    return WIFEXITED(status) ? WEXITSTATUS(status) : 128 + WTERMSIG(status);
}
