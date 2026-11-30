/* Checks whether AVX is usable and, if so, runs one AVX computation.
 * Output is deterministic per route: "avx=1 sum=32.0" when AVX works, "avx=0" when the CPU
 * (or the emulator layer) reports it absent. Two routes that print different lines diverge,
 * which is exactly what the compatibility harness should flag.
 * The AVX function uses a per-function target attribute so the rest of the program contains no
 * AVX instructions and can run on a layer without AVX. */
#include <stdio.h>
#include <immintrin.h>

__attribute__((target("avx")))
static float sum8(void) {
    __m256 a = _mm256_set1_ps(1.5f);
    __m256 b = _mm256_set1_ps(2.5f);
    float out[8];
    _mm256_storeu_ps(out, _mm256_add_ps(a, b));
    float s = 0.0f;
    for (int i = 0; i < 8; i++) s += out[i];
    return s;
}

int main(void) {
    __builtin_cpu_init();
    if (__builtin_cpu_supports("avx"))
        printf("avx=1 sum=%.1f\n", sum8());
    else
        printf("avx=0\n");
    return 0;
}
