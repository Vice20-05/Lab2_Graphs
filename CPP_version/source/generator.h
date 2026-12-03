#pragma once
#include <cstdint>
#include "graf.h"

// Small random number generator (LCG). The Python and Java versions use the
// exact same formula, so the same seed gives the same graph in all 3 languages.
class Rng {
    uint64_t state;
public:
    explicit Rng(uint64_t seed) : state(seed) {}
    uint32_t next() {
        state = state * 6364136223846793005ULL + 1442695040888963407ULL;
        return (uint32_t)(state >> 33);
    }
};

// n nodes, a chain 1-2-...-n (so 1 can always reach n), plus every other edge
// with a chance of density% (0..100); every edge gets a random cost 1..100
Graf randomGraph(int n, int density, uint64_t seed, bool directed);
