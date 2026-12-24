# Blockchain — study guide

## Assignment 1 — Voting Management System on a simple blockchain

**File:** `voting_blockchain.py` · **Tests:** `tests/test_voting.py` (8 tests, all pass)

A menu-driven console app. An admin adds candidates and voters; voters cast one
vote each; every action becomes a transaction stored in a block on a small
blockchain you can print and validate.

### Run it
```
python blockchain/voting_blockchain.py
```
You'll get a menu: add candidate, add voter, cast vote, print the chain,
validate the chain, show results, exit.

### Run the tests
```
pytest blockchain/tests
```

### The one idea to really understand
Each **block** stores the **hash of the block before it** (`previous_hash`). A
hash is a fingerprint of the block's contents. If someone edits an old vote, that
block's fingerprint changes, so its hash no longer matches, and the
`previous_hash` stored in every later block no longer matches either. That chain
of broken links is how `is_chain_valid()` catches tampering — see the test
`test_tampering_is_detected`, which edits an old vote and then shows the chain
reports itself invalid.

The code keeps the blockchain classes free of `input()`/`print()` so the logic
can be tested directly; only the menu loop at the bottom talks to the user. That
separation (logic vs. interface) is a habit worth copying in your own projects.

### Input validation the brief asks for
- No duplicate candidate IDs, no duplicate voter IDs (raises `VotingError`).
- No double voting — a voter's `has_voted` flag is checked and set.
- Votes for unknown candidates or unknown voters are rejected.

## Assignment 2 — Cryptography and Blockchain Fundamentals (concepts)

This one is written/conceptual rather than a program. The key terms to be able
to explain in your own words:

- **Hash function (SHA-256):** turns any input into a fixed-size fingerprint.
  Same input → same hash; change one character → completely different hash; you
  cannot run it backwards. This is what makes a block tamper-evident.
- **Public/private keys (asymmetric crypto):** a voter could sign a vote with a
  private key; anyone can verify it with the matching public key, proving who
  cast it without revealing the key. (Our assignment-1 app keeps it simple and
  doesn't sign votes, but this is the next step.)
- **Block, chain, genesis block:** a block holds data + the previous block's
  hash; the chain is blocks linked by those hashes; the genesis block is the
  first one, with `previous_hash = "0"`.
- **Consensus / immutability:** in a real network many nodes must agree before a
  block is added, which is why rewriting history is impractical. Our single-file
  version skips the network but keeps the tamper-evidence property.

A good submission for assignment 2 is a short write-up of the above, using the
voting app as your concrete example.
