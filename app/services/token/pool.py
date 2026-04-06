"""Quan ly pool Token"""

import random
from typing import Dict, List, Optional, Iterator

from app.services.token.models import TokenInfo, TokenStatus, TokenPoolStats


class TokenPool:
    """Pool Token (quan ly mot nhom Token)"""

    def __init__(self, name: str):
        self.name = name
        self._tokens: Dict[str, TokenInfo] = {}

    def add(self, token: TokenInfo):
        """Them Token"""
        self._tokens[token.token] = token

    def remove(self, token_str: str) -> bool:
        """Xoa Token"""
        if token_str in self._tokens:
            del self._tokens[token_str]
            return True
        return False

    def get(self, token_str: str) -> Optional[TokenInfo]:
        """Lay Token"""
        return self._tokens.get(token_str)

    def select(self, exclude: set = None) -> Optional[TokenInfo]:
        """
        Chon mot Token kha dung
        Chien luoc:
        1. Chon token o trang thai active va con quota
        2. Uu tien token con nhieu quota nhat
        3. Neu quota bang nhau, chon ngau nhien (tranh xung dot dong thoi)
        """
        # Chon token
        available = [
            t
            for t in self._tokens.values()
            if t.status == TokenStatus.ACTIVE and t.quota > 0
            and (not exclude or t.token not in exclude)
        ]

        if not available:
            return None

        # Tim quota lon nhat
        max_quota = max(t.quota for t in available)

        # Loc quota lon nhat
        candidates = [t for t in available if t.quota == max_quota]

        # Chon ngau nhien
        return random.choice(candidates)

    def count(self) -> int:
        """So luong Token"""
        return len(self._tokens)

    def list(self) -> List[TokenInfo]:
        """Lay tat ca Token"""
        return list(self._tokens.values())

    def get_stats(self) -> TokenPoolStats:
        """Lay thong ke cua pool"""
        stats = TokenPoolStats(total=len(self._tokens))

        for token in self._tokens.values():
            stats.total_quota += token.quota

            if token.status == TokenStatus.ACTIVE:
                stats.active += 1
            elif token.status == TokenStatus.DISABLED:
                stats.disabled += 1
            elif token.status == TokenStatus.EXPIRED:
                stats.expired += 1
            elif token.status == TokenStatus.COOLING:
                stats.cooling += 1

        if stats.total > 0:
            stats.avg_quota = stats.total_quota / stats.total

        return stats

    def _rebuild_index(self):
        """Tai tao chi muc (giao dien du phong, dung khi tai du lieu)"""
        pass

    def __iter__(self) -> Iterator[TokenInfo]:
        return iter(self._tokens.values())


__all__ = ["TokenPool"]
