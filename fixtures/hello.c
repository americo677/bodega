/* Smallest useful Windows test program: prints a fixed line and exits with the code given as
 * the first argument (default 0). Build with fixtures/build.sh (needs mingw-w64). */
#include <stdio.h>
#include <stdlib.h>

int main(int argc, char **argv) {
    printf("hello from windows\n");
    return argc > 1 ? atoi(argv[1]) : 0;
}
