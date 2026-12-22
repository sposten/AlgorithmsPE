/* Connection Scan in C, called from Python with ctypes. Same algorithm as
   hopline/route.py's route_scan, over flat arrays. Returns the arrival time or -1. */
#include <limits.h>
#include <stdlib.h>

typedef struct { int dep, arr, from, to; } hop;

/* Walks out of stop s are walk_to[first[s]] .. walk_to[first[s + 1] - 1]. */
static void spread(int s, int *best, int target, const int *first,
                   const int *walk_to, const int *walk_secs, int *ring, int size, char *waiting) {
    int head = 0, count = 1;                /* a ring buffer: first in, first out */
    ring[0] = s;
    waiting[s] = 1;
    while (count > 0) {
        int u = ring[head];
        head = head + 1 == size ? 0 : head + 1;
        count--;
        waiting[u] = 0;
        for (int i = first[u]; i < first[u + 1]; i++) {
            int v = walk_to[i], t = best[u] + walk_secs[i];
            if (t < best[v] && t < best[target]) {
                best[v] = t;
                if (!waiting[v]) {          /* so at most `size` stops ever wait */
                    waiting[v] = 1;
                    ring[(head + count++) % size] = v;
                }
            }
        }
    }
}

int scan(const hop *hops, int nhops, int nstops, const int *first, const int *walk_to,
         const int *walk_secs, int source, int target, int start) {
    int *best = malloc(2 * (size_t)nstops * sizeof *best);
    char *waiting = calloc((size_t)nstops, 1);
    if (!best || !waiting) { free(best); free(waiting); return -1; }
    int *ring = best + nstops;
    for (int i = 0; i < nstops; i++) best[i] = INT_MAX;
    best[source] = start;
    spread(source, best, target, first, walk_to, walk_secs, ring, nstops, waiting);

    int lo = 0, hi = nhops;                 /* first hop with dep >= start */
    while (lo < hi) {
        int mid = lo + (hi - lo) / 2;
        if (hops[mid].dep < start) lo = mid + 1; else hi = mid;
    }
    for (int i = lo; i < nhops && hops[i].dep < best[target]; i++) {
        const hop *h = &hops[i];
        if (best[h->from] <= h->dep && h->arr < best[h->to]) {
            best[h->to] = h->arr;
            spread(h->to, best, target, first, walk_to, walk_secs, ring, nstops, waiting);
        }
    }
    int answer = best[target] == INT_MAX ? -1 : best[target];
    free(best);
    free(waiting);
    return answer;
}
