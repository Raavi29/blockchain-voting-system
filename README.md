# Blockchain voting system

A voting app for the terminal, in plain Python, where every action is stored in a block on a small blockchain. If anyone edits an old vote, the chain stops being valid and the program says so.

An admin adds candidates and voters. Each voter gets one vote. You can print the chain, check it and see the results.

## Run it

```
python voting_blockchain.py
```

It needs Python 3 and nothing else.

## Test it

```
pip install pytest
pytest tests        # 8 tests
```

## How it catches tampering

Each block stores the SHA-256 hash of the block before it. Changing an old vote changes that block's hash, so the hash saved in the next block no longer matches. `is_chain_valid()` walks the chain and finds the break. `test_tampering_is_detected` does exactly that: it edits a vote and checks that the chain reports itself invalid.

The app also refuses duplicate candidate and voter IDs, a second vote from the same voter, and votes from or for anyone unknown.

## Limits

It is one program on one computer. There is no network, no consensus and no signed votes, so whoever holds the file could rebuild the whole chain. The [study notes](docs/GUIDE.md) explain what a real network adds.

## About this repo

This is a worked project based on a Tutedude course, and I am still studying it. It is coursework, not original research, and nothing here was submitted to the course.
