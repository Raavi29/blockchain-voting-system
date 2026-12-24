"""Tests for the blockchain voting system. Run with:  pytest blockchain/tests"""

import os
import sys

import pytest

# Make the parent folder importable so "import voting_blockchain" works.
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from voting_blockchain import VotingSystem, VotingError, Blockchain  # noqa: E402


def test_genesis_block_exists():
    bc = Blockchain()
    assert len(bc.chain) == 1
    assert bc.chain[0].index == 0
    assert bc.chain[0].previous_hash == "0"


def test_add_candidate_and_voter_grow_the_chain():
    s = VotingSystem()
    start = len(s.blockchain.chain)
    s.add_candidate("C1", "Asha")
    s.add_voter("V1", "Bhavin")
    assert len(s.blockchain.chain) == start + 2
    assert "C1" in s.candidates
    assert "V1" in s.voters


def test_duplicate_candidate_rejected():
    s = VotingSystem()
    s.add_candidate("C1", "Asha")
    with pytest.raises(VotingError):
        s.add_candidate("C1", "Someone Else")


def test_duplicate_voter_rejected():
    s = VotingSystem()
    s.add_voter("V1", "Bhavin")
    with pytest.raises(VotingError):
        s.add_voter("V1", "Impostor")


def test_vote_counts_and_no_double_voting():
    s = VotingSystem()
    s.add_candidate("C1", "Asha")
    s.add_voter("V1", "Bhavin")
    s.cast_vote("V1", "C1")
    assert s.results()["C1"] == 1
    assert s.voters["V1"]["has_voted"] is True
    with pytest.raises(VotingError):      # same voter cannot vote twice
        s.cast_vote("V1", "C1")


def test_vote_for_unknown_candidate_or_voter_rejected():
    s = VotingSystem()
    s.add_candidate("C1", "Asha")
    s.add_voter("V1", "Bhavin")
    with pytest.raises(VotingError):
        s.cast_vote("V1", "C999")         # unknown candidate
    with pytest.raises(VotingError):
        s.cast_vote("V999", "C1")         # unknown voter


def test_chain_is_valid_after_normal_use():
    s = VotingSystem()
    s.add_candidate("C1", "Asha")
    s.add_voter("V1", "Bhavin")
    s.cast_vote("V1", "C1")
    assert s.blockchain.is_chain_valid() is True


def test_tampering_is_detected():
    s = VotingSystem()
    s.add_candidate("C1", "Asha")
    s.add_voter("V1", "Bhavin")
    s.cast_vote("V1", "C1")
    # Secretly change an old vote without recomputing the hash chain.
    s.blockchain.chain[3].transactions[0]["candidate_id"] = "C_HACK"
    assert s.blockchain.is_chain_valid() is False
