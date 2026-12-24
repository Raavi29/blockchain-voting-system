"""
Voting Management System on a Simple Blockchain
================================================

A menu-driven console app where an admin adds candidates and voters, voters cast
votes, and every action is recorded as a transaction inside a block on a small
blockchain that can be printed and validated.

Why a blockchain here?  Each block stores a cryptographic hash of the block
before it. If anyone tampers with an old vote, that block's hash changes, which
breaks the "previous_hash" link in every block after it -- so `is_chain_valid()`
can detect tampering. That is the whole point of the exercise: votes become
append-only and tamper-evident.

The blockchain logic lives in classes (Block, Blockchain, VotingSystem) with NO
input()/print() inside them, so they can be unit-tested. The menu loop at the
bottom (run under `if __name__ == "__main__"`) is the only part that talks to
the user.
"""

from __future__ import annotations

import hashlib
import json
import time
from dataclasses import dataclass, field
from typing import Any


# --------------------------------------------------------------------------- #
# Block
# --------------------------------------------------------------------------- #
@dataclass
class Block:
    index: int
    transactions: list[dict[str, Any]]
    previous_hash: str
    timestamp: float = field(default_factory=time.time)
    hash: str = ""

    def compute_hash(self) -> str:
        """SHA-256 over the block's contents (everything except the hash itself).

        We serialise with sort_keys=True so the same data always produces the
        same string, and therefore the same hash.
        """
        payload = {
            "index": self.index,
            "transactions": self.transactions,
            "previous_hash": self.previous_hash,
            "timestamp": self.timestamp,
        }
        encoded = json.dumps(payload, sort_keys=True).encode()
        return hashlib.sha256(encoded).hexdigest()

    def __post_init__(self) -> None:
        if not self.hash:
            self.hash = self.compute_hash()


# --------------------------------------------------------------------------- #
# Blockchain
# --------------------------------------------------------------------------- #
class Blockchain:
    def __init__(self) -> None:
        # The first block ("genesis") has no real transactions and a fixed
        # previous_hash of "0" because there is nothing before it.
        genesis = Block(index=0, transactions=[], previous_hash="0")
        self.chain: list[Block] = [genesis]

    @property
    def last_block(self) -> Block:
        return self.chain[-1]

    def add_block(self, transactions: list[dict[str, Any]]) -> Block:
        """Append a new block that links to the current last block."""
        block = Block(
            index=self.last_block.index + 1,
            transactions=transactions,
            previous_hash=self.last_block.hash,
        )
        self.chain.append(block)
        return block

    def is_chain_valid(self) -> bool:
        """Return True only if every block's stored hash still matches its
        contents AND each block points at the real hash of the block before it.
        """
        for i in range(1, len(self.chain)):
            current = self.chain[i]
            previous = self.chain[i - 1]
            if current.hash != current.compute_hash():
                return False  # this block's contents were changed
            if current.previous_hash != previous.hash:
                return False  # the link to the previous block is broken
        return True


# --------------------------------------------------------------------------- #
# Voting system (uses the blockchain to record actions)
# --------------------------------------------------------------------------- #
class VotingError(Exception):
    """Raised for invalid voting actions (duplicate IDs, double voting, ...)."""


class VotingSystem:
    def __init__(self) -> None:
        self.blockchain = Blockchain()
        # candidate_id -> {"name": str, "votes": int}
        self.candidates: dict[str, dict[str, Any]] = {}
        # voter_id -> {"name": str, "has_voted": bool}
        self.voters: dict[str, dict[str, Any]] = {}

    # ---- admin actions ---------------------------------------------------- #
    def add_candidate(self, candidate_id: str, name: str) -> None:
        candidate_id = candidate_id.strip()
        name = name.strip()
        if not candidate_id or not name:
            raise VotingError("Candidate ID and name cannot be empty.")
        if candidate_id in self.candidates:
            raise VotingError(f"Candidate ID '{candidate_id}' already exists.")
        self.candidates[candidate_id] = {"name": name, "votes": 0}
        self.blockchain.add_block(
            [{"action": "add_candidate", "candidate_id": candidate_id, "name": name}]
        )

    def add_voter(self, voter_id: str, name: str) -> None:
        voter_id = voter_id.strip()
        name = name.strip()
        if not voter_id or not name:
            raise VotingError("Voter ID and name cannot be empty.")
        if voter_id in self.voters:
            raise VotingError(f"Voter ID '{voter_id}' already exists.")
        self.voters[voter_id] = {"name": name, "has_voted": False}
        self.blockchain.add_block(
            [{"action": "add_voter", "voter_id": voter_id, "name": name}]
        )

    # ---- voting ----------------------------------------------------------- #
    def cast_vote(self, voter_id: str, candidate_id: str) -> None:
        voter_id = voter_id.strip()
        candidate_id = candidate_id.strip()
        if voter_id not in self.voters:
            raise VotingError(f"No voter with ID '{voter_id}'.")
        if candidate_id not in self.candidates:
            raise VotingError(f"No candidate with ID '{candidate_id}'.")
        if self.voters[voter_id]["has_voted"]:
            raise VotingError(f"Voter '{voter_id}' has already voted.")

        self.voters[voter_id]["has_voted"] = True
        self.candidates[candidate_id]["votes"] += 1
        self.blockchain.add_block(
            [{"action": "cast_vote", "voter_id": voter_id, "candidate_id": candidate_id}]
        )

    # ---- reporting -------------------------------------------------------- #
    def results(self) -> dict[str, int]:
        """candidate_id -> vote count (handy for tests and a results screen)."""
        return {cid: info["votes"] for cid, info in self.candidates.items()}


# --------------------------------------------------------------------------- #
# Menu loop (the only part that uses input()/print())
# --------------------------------------------------------------------------- #
def _print_chain(system: VotingSystem) -> None:
    for block in system.blockchain.chain:
        print(f"\nBlock #{block.index}")
        print(f"  timestamp     : {block.timestamp}")
        print(f"  transactions  : {block.transactions}")
        print(f"  previous_hash : {block.previous_hash}")
        print(f"  hash          : {block.hash}")


def main() -> None:  # pragma: no cover  (interactive; logic is tested separately)
    system = VotingSystem()
    menu = (
        "\n==== Voting Management System ====\n"
        "1. Add Candidate\n"
        "2. Add Voter\n"
        "3. Cast Vote\n"
        "4. Print Blockchain\n"
        "5. Validate Chain\n"
        "6. Show Results\n"
        "7. Exit\n"
        "Choose an option: "
    )
    while True:
        choice = input(menu).strip()
        try:
            if choice == "1":
                cid = input("Candidate ID: ")
                name = input("Candidate name: ")
                system.add_candidate(cid, name)
                print("Candidate added.")
            elif choice == "2":
                vid = input("Voter ID: ")
                name = input("Voter name: ")
                system.add_voter(vid, name)
                print("Voter added.")
            elif choice == "3":
                vid = input("Voter ID: ")
                cid = input("Candidate ID to vote for: ")
                system.cast_vote(vid, cid)
                print("Vote cast.")
            elif choice == "4":
                _print_chain(system)
            elif choice == "5":
                print("Chain valid." if system.blockchain.is_chain_valid()
                      else "Chain INVALID - tampering detected!")
            elif choice == "6":
                if not system.candidates:
                    print("No candidates yet.")
                for cid, votes in system.results().items():
                    print(f"  {cid} ({system.candidates[cid]['name']}): {votes} vote(s)")
            elif choice == "7":
                print("Goodbye.")
                break
            else:
                print("Please choose 1-7.")
        except VotingError as e:
            print(f"Error: {e}")


if __name__ == "__main__":
    main()
