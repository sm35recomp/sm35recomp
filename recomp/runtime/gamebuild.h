// Builds the game code library (runtime/gamelib.h) on the player's machine, from their own game files: the generator
// (tools/gen.py; shipped frozen as lasgen/) turns exefs/main and exefs/sdk into C, the bundled compiler (zig/) builds
// that into <game_dir>/lasgame.*. The C and the objects are deleted afterwards.
#pragma once
#include <stdbool.h>
#include <stddef.h>

#ifdef __cplusplus
extern "C" {
#endif

// The progress text begins with this once fewer compilers run because one died for want of memory (#117).
#define GAMEBUILD_FEWER "Memory ran low"

typedef struct {
    // now and then, from the calling thread: how far the whole build is (0..1) and what it's doing
    void (*progress)(double fraction, const char *step);
    int jobs;  // compiler processes at once (>= 1; gamebuild_default_jobs). Halved when one dies for want of memory.
} GameBuildOpts;

// Compiler processes at once for this machine: one per core, as the memory free now allows; RECOMP_BUILD_JOBS=<n> sets
// it (runtime/build_jobs.h). Logs what it went by.
int gamebuild_default_jobs(void);

// Builds it (a few minutes). false: why says what went wrong (details in the log).
bool gamebuild_run(const char *game_dir, const GameBuildOpts *opts, char *why, size_t why_size);
// The generator and the compiler are there (shipped builds; a source checkout with tools/venv and clang).
bool gamebuild_available(void);
// The Python the generator and the setup scripts (runtime/ui/launcher.mm) run with: the one that comes with the
// package (python/), else tools/venv (a source checkout, or a package whose player made it). Also sets up the
// environment the children get (no bytecode written into the app, no user site-packages, UTF-8). false: none.
bool gamebuild_python(char *out, size_t n);

#ifdef __cplusplus
}
#endif
