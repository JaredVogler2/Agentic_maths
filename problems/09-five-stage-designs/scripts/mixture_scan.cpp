// Independent full calendar scan for MIXTURES.md. No prefix pruning.
// Read the four lines produced by python3 scripts/mixture.py --scan.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <string>
#ifdef NDEBUG
#error Build with assertions enabled
#endif
using namespace std;
using I = uint64_t;
constexpr I scale = 1000000000000ULL, mult = 1000000000ULL;
constexpr int M = 73;
using Row = array<I, M>;
Row null_mass[M], stop_cost[M], terminal[M];
int calendar[5];
I bound, tested, passed;

void masses(Row *out, int h, int horizon) {
    out[0][0] = scale*100000;
    for (int t=1; t<=horizon; ++t)
        for (int j=0; j<=t; ++j)
            out[t][j] = (out[t-1][j]*(20-h) +
                          (j ? out[t-1][j-1]*h : 0))/20;
}

I weighted(I x, I multiplier) {
    return static_cast<I>(static_cast<unsigned __int128>(x)*multiplier/(mult*100000));
}

// Costs are summed over all ordered histories in a count class.
// Given a count j after t observations, the last observation was a
// success in a fraction j/t of those histories.
void scan(int remaining, int next, Row suffix) {
    Row row{};
    for (int t=next-1; t>=remaining; --t) {
        I total = t*scale;
        for (int j=0; j<=t; ++j) {
            suffix[j] = (suffix[j]*(t+1-j) + suffix[j+1]*(j+1))/(t+1);
            row[j] = min(stop_cost[t][j], suffix[j] + (next-t)*null_mass[t][j]);
            if (remaining == 1) total += row[j];
        }
        calendar[remaining-1] = t;
        if (remaining > 1) {
            scan(remaining-1, t, row);
        } else {
            ++tested;
            if (total <= bound) {
                ++passed;
                cout << "  candidate";
                for (int s : calendar) cout << ' ' << s;
                cout << '\n';
            }
        }
    }
}

int main(int argc, char** argv) {
    bool tilts = argc == 2 && string(argv[1]) == "--tilts";
    assert(argc == 1 || tilts);
    int h, n, cases = 0;
    I A, B;
    while (cin >> h >> n >> A >> B >> bound) {
        assert((h==6 || h==10) && 5<=n && n<=72);
        assert(A<22000*mult && B<22000*mult);
        cout << "p0=" << h << "/20 cap=" << n << '\n';
        masses(null_mass,h,n);
        masses(stop_cost,h+3,n);
        tested = passed = 0;
        for (int t=1; t<=n; ++t) {
            for (int j=0; j<=t; ++j) {
                stop_cost[t][j] = weighted(stop_cost[t][j],B);
                terminal[t][j] = min(stop_cost[t][j],weighted(null_mass[t][j],A));
                null_mass[t][j] /= 100000;
            }
            calendar[4] = t;
            if (t>=5) scan(4,t,terminal[t]);
        }
        I choose = 1;
        for (int i=1; i<=5; ++i) choose = choose*(n+1-i)/i;
        cout << "tested " << tested << " retained " << passed << '\n';
        assert(tested==choose && (passed==3 || (tilts && passed==4)));
        ++cases;
    }
    assert(cin.eof() && cases==(tilts ? 12 : 4));
}
