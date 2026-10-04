"""Tail probabilities for S1 Table 1 averages: P(mean of k i.i.d. r_II <= published) under uniform sampling of
n distinct components from {lo..99}, estimated by (i) a large exact-count sample of r_II values from venum and
(ii) Monte Carlo resampling of k-means from that empirical distribution. Usage: table1_tail.py seed K lo n:k:pub ..."""
import random, subprocess, sys, os, collections
HERE = os.path.dirname(os.path.abspath(__file__))
seed, K, lo = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
rng = random.Random(seed)
for spec in sys.argv[4:]:
    n, k, pub = spec.split(':'); n, k, pub = int(n), int(k), float(pub)
    inp = ''.join(f"{n} 1 {' '.join(map(str, rng.sample(range(lo, 100), n)))}\n" for _ in range(K))
    out = subprocess.run([os.path.join(HERE, 'venum'), '--noflip', '--allow1'], input=inp, capture_output=True,
                         text=True, check=True).stdout.strip().split('\n')
    assert len(out) == K
    cnt = []
    for line in out:
        kv = dict(t.split('=', 1) for t in line.split()); cnt.append(int(kv['nVII'])); nV = int(kv['nV'])
    hist = collections.Counter(cnt)
    r = [100 * c / nV for c in cnt]
    mu = sum(r) / K
    B = 200000; hits = 0
    for _ in range(B):
        if sum(rng.choice(r) for _ in range(k)) / k <= pub: hits += 1
    top = sorted(hist.items(), key=lambda t: -t[1])[:6]
    print(f"n={n} k={k} published={pub} sample_K={K} pool={lo}..99 mean={mu:.2f} |V_I|={nV} "
          f"most_common_|V_II|={top} P(mean_k<=published)~{hits}/{B}")
print(f"instances_checked={K * (len(sys.argv) - 4)}")
