"""Streaming preprocessor stubs.

Provides tokenization, simple sketch counters and feature hashing stubs.
"""
from collections import defaultdict
import hashlib


def tokenize_raw(raw_line: str):
    # Very small tokenizer for demo purposes
    return raw_line.strip().split()


class CountMinSketch:
    def __init__(self, width=1000):
        self.width = width
        self.table = defaultdict(int)

    def add(self, key, count=1):
        h = int(hashlib.sha256(key.encode()).hexdigest(), 16)
        idx = h % self.width
        self.table[idx] += count

    def estimate(self, key):
        h = int(hashlib.sha256(key.encode()).hexdigest(), 16)
        idx = h % self.width
        return self.table[idx]


def feature_hash(features, dim=128):
    vec = [0] * dim
    for f in features:
        h = int(hashlib.md5(f.encode()).hexdigest(), 16)
        vec[h % dim] += 1
    return vec
