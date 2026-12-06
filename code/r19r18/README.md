# Exact GEMAS boundary replay (R19R18)

Run `python code/r19r18/verify_gemas_301.py` (Python 3.10+, standard library only). Compare `gemas_pair_exact.json` with `code/r19r18/expected_gemas_301.json`. This is the original probability calculation, with only the private-archive loader replaced by a SHA-256-locked public CSV.

The minimum is 301 for the declared unrestricted high-first selection against a uniform 419-record reference on the primary 2097-record frame. At k=300, a pair-union lower bound exceeds 0.05; at k=301 a Hunter spanning-tree upper bound is below 0.05. This brackets the relevant probability, not the exact joint probability; it is not an 80% recovery certificate or a future-site guarantee. Source: [GSI GEMAS ledger](../../data/gemas/README.md). Hunter (1976), DOI 10.2307/3212481.
