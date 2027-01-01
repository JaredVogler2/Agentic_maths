# Sources and rights

## Primary data and transformations

Yiyu Liu, Minlan Yu and Juncheng Yang (2026), [When Fancy Eviction Fails](https://arxiv.org/abs/2609.28870) and the associated [LLM Prefix-Cache Block Traces](https://huggingface.co/datasets/harvardMadsys/2026_prefixcache/tree/ba89a343a048073dda72617bb6087910da6214d0) by Harvard Madsys. The archive is licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Retain this credit and link when redistributing its adaptations. No endorsement is implied.

- [freeinference.lcp.zst](https://huggingface.co/datasets/harvardMadsys/2026_prefixcache/resolve/ba89a343a048073dda72617bb6087910da6214d0/freeinference.lcp.zst), SHA-256 `39f75bbba1ce912546517802719ef7742d0db7fa53dcbc66681bba090aa5d1f7`
- [chutes.lcp.zst](https://huggingface.co/datasets/harvardMadsys/2026_prefixcache/resolve/ba89a343a048073dda72617bb6087910da6214d0/chutes.lcp.zst), SHA-256 `da57f89c74db817c121d24d3d6e4bc415eb7dd54aa72548c6971a991bd99970b`

The [PrefixSim format](https://github.com/cacheMon/PrefixSim/blob/main/doc/lcp_format.md) defines version 1 packed records, timing and block identifiers. This folder includes transformed geometries under the same CC BY 4.0 terms. We retained input block counts, within-group common-prefix lengths and two binary flags. We removed identifiers, timestamps, text, next accesses and cross-group mappings. Arrival and completion order groupings use the same files and cannot be counted as independent replications. The recorded cache simulator and our one-path optimization answer different questions.

## Nearest prior work

A targeted screen used depth-first deliveryman, sales-delivery man, traveling repairman, minimum latency, budgeted tree routing, prefix-cache scheduling and cache-hit versus latency terminology.

- [Averbakh and Berman (1995)](https://doi.org/10.1002/net.3230250204) and [Webb (1996)](https://doi.org/10.1287/trsc.30.2.134) treat related routing objectives. Abstracts were consulted. Obtain both full texts before a priority claim, particularly Webb's bounds. The downward ratio includes a sum-of-heights shift absent from raw symmetric latency.
- [Alpern and Lidbetter (2020)](https://arxiv.org/abs/1910.13178) ask when depth-first paths are optimal. The present construction maximizes a ratio over positive length trees with equal leaf weights. [Blum et al. (1994)](https://doi.org/10.1145/195058.195125) supply classical minimum latency background. Neither the routing transformation nor geometric target selection is presented as a stand-alone discovery.
- [SGLang](https://arxiv.org/abs/2312.07104) includes the offline hit-rate argument. [HAServe](https://arxiv.org/abs/2605.08581) explicitly distinguishes reuse and latency and studies a much richer serving problem. The proposed contribution is the extremal ratio, the sharp equal-height limit, and the height and rework tradeoff in this restricted model. The trace checks are exploratory.

The [equal-height supplement](HEIGHT.md) uses a five-group construction, an inequality for delayed boundaries and a random choice of splits on the tree. Its proof and generated tests use no additional empirical data. The priority search is incomplete. In particular, a lead investigator should check latent overlap with bicriteria delivery, machine scheduling with shared setups, and rooted search on trees.

## Finite storage

The [additional comparisons](CACHE_SOURCES.md) describe prior work in memory-constrained scheduling, tree search and caching. The [finite-storage experiments](CACHE_TESTS.md) reuse the same two source traces and geometries. Counts from these further transformations retain the original attributions and the CC BY 4.0 terms stated above.
