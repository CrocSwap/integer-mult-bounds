// Optional discovery replay. Floating point affects the search path only.
// Verification uses the concrete list and no floating point.
#include <bit>
#include <cmath>
#include <iostream>
#include <random>

int main() {
    constexpr unsigned n = 19;
    std::mt19937 random(19);
    unsigned hit[16]{};
    for (unsigned h=1; h<16; ++h)
        for (unsigned x=1; x<16; ++x)
            if (std::popcount(h & x) % 2) hit[h] |= 1u << x;
    for (int restart=0; restart<100; ++restart) {
        unsigned active[3][16]{}, forms[3][n];
        for (unsigned i=0; i<3; ++i)
            for (unsigned j=0; j<n; ++j) {
                unsigned h = forms[i][j] = random()%15 + 1;
                for (unsigned x=1; x<16; ++x)
                    if ((hit[h] >> x) & 1) active[i][x] |= 1u << j;
            }
        auto missing = [&](unsigned k) {
            int count = 0;
            for (unsigned x=1; x<16; ++x)
                for (unsigned y=1; y<16; ++y) {
                    unsigned mask = active[(k+1)%3][x] & active[(k+2)%3][y];
                    unsigned seen = 0;
                    while (mask && seen != 0xfffe) {
                        seen |= hit[forms[k][std::countr_zero(mask)]];
                        mask &= mask-1;
                    }
                    count += 15 - std::popcount(seen);
                }
            return count;
        };
        int old = missing(2);
        for (int step=0; step<100000; ++step) {
            unsigned i=random()%3, j=random()%n, k=random()%n;
            unsigned a=forms[i][j], b=random()%3 ? forms[i][k] : random()%15+1;
            if (a == b) continue;
            bool swap = (forms[i][k] == b);
            auto toggle = [&]() {
                forms[i][j] ^= a^b;
                if (swap) forms[i][k] ^= a^b;
                for (unsigned r=hit[a^b]; r; r &= r-1)
                    active[i][std::countr_zero(r)] ^= (1u<<j) | (unsigned(swap)<<k);
            };
            toggle();
            int next = missing(i);
            double temperature = 5.0 * std::pow(.04, step/100000.);
            if (next <= old || random() * 0x1p-32 < std::exp((old-next)/temperature))
                old = next;
            else toggle();
            if (!old) {
                for (unsigned l=0; l<n; ++l)
                    std::cout << std::hex << forms[0][l] << forms[1][l] << forms[2][l]
                              << (l+1 == n ? '\n' : ' ');
                return 0;
            }
        }
    }
    return 1;
}
