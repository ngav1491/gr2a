"""
Mo hinh du lieu Token

Quy tac quota:
- Tai khoan Basic moi mac dinh co 80 quota
- Tai khoan Super moi mac dinh co 140 quota
- Sau khi dat lai se tro ve gia tri mac dinh
- lowEffort tru 1, highEffort tru 4
"""

from enum import Enum
from typing import Optional, List
from pydantic import BaseModel, Field
from datetime import datetime


# Quota mac dinh
BASIC__DEFAULT_QUOTA = 80
SUPER_DEFAULT_QUOTA = 140

# Nguong loi
FAIL_THRESHOLD = 5


class TokenStatus(str, Enum):
    """Trang thai Token"""

    ACTIVE = "active"
    DISABLED = "disabled"
    EXPIRED = "expired"
    COOLING = "cooling"


class EffortType(str, Enum):
    """Loai tieu hao cua request"""

    LOW = "low"  # Tru 1
    HIGH = "high"  # Tru 4


EFFORT_COST = {
    EffortType.LOW: 1,
    EffortType.HIGH: 4,
}


class TokenInfo(BaseModel):
    """Thong tin Token"""

    token: str
    status: TokenStatus = TokenStatus.ACTIVE
    quota: int = BASIC__DEFAULT_QUOTA

    # Thong ke
    created_at: int = Field(
        default_factory=lambda: int(datetime.now().timestamp() * 1000)
    )
    last_used_at: Optional[int] = None
    use_count: int = 0

    # Theo doi loi
    fail_count: int = 0
    last_fail_at: Optional[int] = None
    last_fail_reason: Optional[str] = None

    # Quan ly cooling
    last_sync_at: Optional[int] = None  # Thoi diem dong bo lan cuoi

    # Mo rong
    tags: List[str] = Field(default_factory=list)
    note: str = ""
    last_asset_clear_at: Optional[int] = None

    def is_available(self) -> bool:
        """Kiem tra xem co kha dung hay khong (trang thai binh thuong va quota > 0)"""
        return self.status == TokenStatus.ACTIVE and self.quota > 0

    def consume(self, effort: EffortType = EffortType.LOW) -> int:
        """
        Tieu hao quota

        Args:
            effort: LOW tru 1 quota va tinh 1 lan, HIGH tru 4 quota va tinh 4 lan

        Returns:
            Luong quota bi tru thuc te
        """
        cost = EFFORT_COST[effort]
        actual_cost = min(cost, self.quota)

        self.last_used_at = int(datetime.now().timestamp() * 1000)
        self.use_count += actual_cost  # Dung actual_cost de tranh dem qua muc khi quota khong du
        self.quota = max(0, self.quota - actual_cost)

        # Luu y: khong dua fail_count ve 0 tai day; chi record_success() moi dat lai
        # Cach nay tranh viec goi consume sau khi loi lam reset bo dem loi

        if self.quota == 0:
            self.status = TokenStatus.COOLING
        elif self.status == TokenStatus.COOLING:
            # Chi phuc hoi tu COOLING, khong phuc hoi tu EXPIRED
            self.status = TokenStatus.ACTIVE

        return actual_cost

    def update_quota(self, new_quota: int):
        """
        Cap nhat quota (dung cho dong bo API)

        Args:
            new_quota: Gia tri quota moi
        """
        self.quota = max(0, new_quota)

        if self.quota == 0:
            self.status = TokenStatus.COOLING
        elif self.quota > 0 and self.status in [
            TokenStatus.COOLING,
            TokenStatus.EXPIRED,
        ]:
            self.status = TokenStatus.ACTIVE

    def reset(self, default_quota: Optional[int] = None):
        """Dat lai quota ve gia tri mac dinh"""
        quota = BASIC__DEFAULT_QUOTA if default_quota is None else default_quota
        self.quota = max(0, int(quota))
        self.status = TokenStatus.ACTIVE
        self.fail_count = 0
        self.last_fail_reason = None

    def record_fail(
        self,
        status_code: int = 401,
        reason: str = "",
        threshold: Optional[int] = None,
    ):
        """Ghi nhan loi, khi dat nguong se tu dong danh dau expired"""
        # Chi tinh loi voi 401
        if status_code != 401:
            return

        self.fail_count += 1
        self.last_fail_at = int(datetime.now().timestamp() * 1000)
        self.last_fail_reason = reason

        limit = FAIL_THRESHOLD if threshold is None else threshold
        if self.fail_count >= limit:
            self.status = TokenStatus.EXPIRED

    def record_success(self, is_usage: bool = True):
        """Ghi nhan thanh cong, xoa bo dem loi va cap nhat trang thai theo quota"""
        self.fail_count = 0
        self.last_fail_at = None
        self.last_fail_reason = None

        if is_usage:
            self.use_count += 1
            self.last_used_at = int(datetime.now().timestamp() * 1000)

        if self.quota == 0:
            self.status = TokenStatus.COOLING
        else:
            self.status = TokenStatus.ACTIVE

    def need_refresh(self, interval_hours: int = 8) -> bool:
        """Kiem tra xem co can lam moi quota khong"""
        if self.status != TokenStatus.COOLING:
            return False

        if self.last_sync_at is None:
            return True

        now = int(datetime.now().timestamp() * 1000)
        interval_ms = interval_hours * 3600 * 1000
        return (now - self.last_sync_at) >= interval_ms

    def mark_synced(self):
        """Danh dau da dong bo"""
        self.last_sync_at = int(datetime.now().timestamp() * 1000)


class TokenPoolStats(BaseModel):
    """Thong ke pool Token"""

    total: int = 0
    active: int = 0
    disabled: int = 0
    expired: int = 0
    cooling: int = 0
    total_quota: int = 0
    avg_quota: float = 0.0


__all__ = [
    "TokenStatus",
    "TokenInfo",
    "TokenPoolStats",
    "EffortType",
    "EFFORT_COST",
    "BASIC__DEFAULT_QUOTA",
    "SUPER_DEFAULT_QUOTA",
    "FAIL_THRESHOLD",
]
