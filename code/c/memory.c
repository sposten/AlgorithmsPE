/* Same additions, different memory order. cc -O2 memory.c -o memory && ./memory */
#include <stdio.h>
#include <stdlib.h>
#include <time.h>

enum { N = 1 << 24 };                       /* 16.8 million items */

typedef struct node { struct node *next; long value; } node;

static double now(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return (double)t.tv_sec + (double)t.tv_nsec / 1e9;
}

static unsigned long long state = 88172645463325252ull;
static unsigned long long rnd(void) {       /* xorshift: a small, fast generator */
    state ^= state << 13; state ^= state >> 7; state ^= state << 17;
    return state;
}

static void report(const char *name, double secs, long sum) {
    printf("%-34s %6.2f ns per item   (sum %ld)\n", name, secs * 1e9 / N, sum);
}

int main(void) {
    long *a = malloc(N * sizeof *a);
    int *order = malloc(N * sizeof *order);
    node *nodes = malloc(N * sizeof *nodes);
    if (!a || !order || !nodes) return 1;
    for (int i = 0; i < N; i++) { a[i] = i % 10; order[i] = i; }
    for (int i = N - 1; i > 0; i--) {       /* Fisher-Yates shuffle */
        int j = (int)(rnd() % (unsigned)(i + 1)), t = order[i];
        order[i] = order[j]; order[j] = t;
    }
    double best[4] = {1e9, 1e9, 1e9, 1e9};
    long sums[4] = {0};
    for (int run = 0; run < 5; run++) {
        for (int kind = 0; kind < 4; kind++) {
            if (kind >= 2) {                /* link the nodes in memory order, or shuffled */
                for (int i = 0; i < N; i++) {
                    int here = kind == 2 ? i : order[i];
                    int next = i + 1 == N ? -1 : kind == 2 ? i + 1 : order[i + 1];
                    nodes[here] = (node){next < 0 ? NULL : &nodes[next], a[here]};
                }
            }
            long sum = 0;
            double t = now();
            if (kind == 0) for (int i = 0; i < N; i++) sum += a[i];
            if (kind == 1) for (int i = 0; i < N; i++) sum += a[order[i]];
            if (kind >= 2)
                for (node *p = &nodes[kind == 2 ? 0 : order[0]]; p; p = p->next) sum += p->value;
            t = now() - t;
            if (t < best[kind]) best[kind] = t;
            sums[kind] = sum;
        }
    }
    report("array, in order", best[0], sums[0]);
    report("array, shuffled order", best[1], sums[1]);
    report("linked list, nodes in order", best[2], sums[2]);
    report("linked list, nodes shuffled", best[3], sums[3]);
    free(a); free(order); free(nodes);
    return 0;
}
