#include "penstock.h"
#include "penstock_runtime.h"
#include <stdio.h>
#include <string.h>

int main(int argc, char** argv) {
    printf("Penstock Hydraulic Transient & Network Simulator v%d.%d.%d\n",
           PENSTOCK_VERSION_MAJOR, PENSTOCK_VERSION_MINOR, PENSTOCK_VERSION_PATCH);
    if (argc == 2 && strcmp(argv[1], "--version") == 0) {
        return 0;
    }
    if (argc == 1 || (argc == 2 && (strcmp(argv[1], "--help") == 0 ||
                                   strcmp(argv[1], "-h") == 0))) {
        puts("Usage: penstock [--help|--version]");
        puts("This native launcher does not run simulations. From a source checkout, use 'make demo'.");
        return 0;
    }
    fprintf(stderr, "Error: the native penstock launcher does not implement command '%s'. See --help.\n", argv[1]);
    return 2;
}
