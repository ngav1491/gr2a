"""Lop facade cua dich vu Token"""

from typing import List, Optional, Dict

from app.services.token.models import TokenInfo, EffortType


class TokenService:
    """
    Lop facade cua dich vu Token

    Cung cap API don gian hoa, an di chi tiet trien khai ben trong
    """

    @staticmethod
    async def _get_manager():
        from app.services.token.manager import get_token_manager

        return await get_token_manager()

    @staticmethod
    async def get_token(pool_name: str = "ssoBasic") -> Optional[str]:
        """
        Lay Token kha dung

        Args:
            pool_name: Ten pool Token

        Returns:
            Chuoi Token (khong kem tien to sso=) hoac None
        """
        manager = await TokenService._get_manager()
        return manager.get_token(pool_name)

    @staticmethod
    async def consume(token: str, effort: EffortType = EffortType.LOW) -> bool:
        """
        Tieu hao quota Token (uoc luong cuc bo)

        Args:
            token: Chuoi Token
            effort: Muc tieu hao

        Returns:
            Thanh cong hay khong
        """
        manager = await TokenService._get_manager()
        return await manager.consume(token, effort)

    @staticmethod
    async def sync_usage(token: str, effort: EffortType = EffortType.LOW) -> bool:
        """
        Dong bo muc su dung Token (uu tien API, ha cap ve cuc bo)

        Args:
            token: Chuoi Token
            effort: Muc tieu hao khi ha cap

        Returns:
            Thanh cong hay khong
        """
        manager = await TokenService._get_manager()
        return await manager.sync_usage(token, effort)

    @staticmethod
    async def record_fail(token: str, status_code: int = 401, reason: str = "") -> bool:
        """
        Ghi nhan loi cua Token

        Args:
            token: Chuoi Token
            status_code: Ma trang thai HTTP
            reason: Nguyen nhan that bai

        Returns:
            Thanh cong hay khong
        """
        manager = await TokenService._get_manager()
        return await manager.record_fail(token, status_code, reason)

    @staticmethod
    async def add_token(token: str, pool_name: str = "ssoBasic") -> bool:
        """
        Them Token

        Args:
            token: Chuoi Token
            pool: Ten pool Token

        Returns:
            Thanh cong hay khong
        """
        manager = await TokenService._get_manager()
        return await manager.add(token, pool_name)

    @staticmethod
    async def remove_token(token: str) -> bool:
        """
        Xoa Token

        Args:
            token: Chuoi Token

        Returns:
            Thanh cong hay khong
        """
        manager = await TokenService._get_manager()
        return await manager.remove(token)

    @staticmethod
    async def reset_token(token: str) -> bool:
        """
        Dat lai mot Token

        Args:
            token: Chuoi Token

        Returns:
            Thanh cong hay khong
        """
        manager = await TokenService._get_manager()
        return await manager.reset_token(token)

    @staticmethod
    async def reset_all():
        """Dat lai tat ca Token"""
        manager = await TokenService._get_manager()
        await manager.reset_all()

    @staticmethod
    async def get_stats() -> Dict[str, dict]:
        """
        Lay thong tin thong ke

        Returns:
            Thong ke cua tung pool
        """
        manager = await TokenService._get_manager()
        return manager.get_stats()

    @staticmethod
    async def list_tokens(pool_name: str = "ssoBasic") -> List[TokenInfo]:
        """
        Lay tat ca Token trong pool chi dinh

        Args:
            pool_name: Ten pool Token

        Returns:
            Danh sach Token
        """
        manager = await TokenService._get_manager()
        return manager.get_pool_tokens(pool_name)


__all__ = ["TokenService"]
