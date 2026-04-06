"""
Dich vu quan ly mo hinh Grok
"""

from enum import Enum
from typing import Optional, Tuple, List
from pydantic import BaseModel, Field

from app.core.config import get_config
from app.core.exceptions import ValidationException


class Tier(str, Enum):
    """Cap do mo hinh"""

    BASIC = "basic"
    SUPER = "super"


class Cost(str, Enum):
    """Loai chi phi"""

    LOW = "low"
    HIGH = "high"


class ModelInfo(BaseModel):
    """Thong tin mo hinh"""

    model_id: str
    grok_model: str
    model_mode: str
    tier: Tier = Field(default=Tier.BASIC)
    cost: Cost = Field(default=Cost.LOW)
    display_name: str
    description: str = ""
    is_image: bool = False
    is_image_edit: bool = False
    is_video: bool = False
    public: bool = True


class ModelService:
    """Dich vu quan ly mo hinh"""

    MODELS = [
        ModelInfo(
            model_id="grok-3",
            grok_model="grok-3",
            model_mode="MODEL_MODE_GROK_3",
            tier=Tier.BASIC,
            cost=Cost.LOW,
            display_name="GROK-3",
            is_image=False,
            is_image_edit=False,
            is_video=False,
        ),
        ModelInfo(
            model_id="grok-3-mini",
            grok_model="grok-3",
            model_mode="MODEL_MODE_GROK_3_MINI_THINKING",
            tier=Tier.BASIC,
            cost=Cost.LOW,
            display_name="GROK-3-MINI",
            is_image=False,
            is_image_edit=False,
            is_video=False,
        ),
        ModelInfo(
            model_id="grok-3-thinking",
            grok_model="grok-3",
            model_mode="MODEL_MODE_GROK_3_THINKING",
            tier=Tier.BASIC,
            cost=Cost.LOW,
            display_name="GROK-3-THINKING",
            is_image=False,
            is_image_edit=False,
            is_video=False,
        ),
        ModelInfo(
            model_id="grok-4",
            grok_model="grok-4",
            model_mode="MODEL_MODE_GROK_4",
            tier=Tier.BASIC,
            cost=Cost.LOW,
            display_name="GROK-4",
            is_image=False,
            is_image_edit=False,
            is_video=False,
        ),
        ModelInfo(
            model_id="grok-4-mini",
            grok_model="grok-4-mini",
            model_mode="MODEL_MODE_GROK_4_MINI_THINKING",
            tier=Tier.BASIC,
            cost=Cost.LOW,
            display_name="GROK-4-MINI",
            is_image=False,
            is_image_edit=False,
            is_video=False,
        ),
        ModelInfo(
            model_id="grok-4-thinking",
            grok_model="grok-4",
            model_mode="MODEL_MODE_GROK_4_THINKING",
            tier=Tier.BASIC,
            cost=Cost.LOW,
            display_name="GROK-4-THINKING",
            is_image=False,
            is_image_edit=False,
            is_video=False,
        ),
        ModelInfo(
            model_id="grok-4-heavy",
            grok_model="grok-4",
            model_mode="MODEL_MODE_HEAVY",
            tier=Tier.SUPER,
            cost=Cost.HIGH,
            display_name="GROK-4-HEAVY",
            is_image=False,
            is_image_edit=False,
            is_video=False,
        ),
        ModelInfo(
            model_id="grok-4.1-mini",
            grok_model="grok-4-1-thinking-1129",
            model_mode="MODEL_MODE_GROK_4_1_MINI_THINKING",
            tier=Tier.BASIC,
            cost=Cost.LOW,
            display_name="GROK-4.1-MINI",
            is_image=False,
            is_image_edit=False,
            is_video=False,
        ),
        ModelInfo(
            model_id="grok-4.1-fast",
            grok_model="grok-4-1-thinking-1129",
            model_mode="MODEL_MODE_FAST",
            tier=Tier.BASIC,
            cost=Cost.LOW,
            display_name="GROK-4.1-FAST",
            is_image=False,
            is_image_edit=False,
            is_video=False,
        ),
        ModelInfo(
            model_id="grok-4.1-expert",
            grok_model="grok-4-1-thinking-1129",
            model_mode="MODEL_MODE_EXPERT",
            tier=Tier.BASIC,
            cost=Cost.HIGH,
            display_name="GROK-4.1-EXPERT",
            is_image=False,
            is_image_edit=False,
            is_video=False,
        ),
        ModelInfo(
            model_id="grok-4.1-thinking",
            grok_model="grok-4-1-thinking-1129",
            model_mode="MODEL_MODE_GROK_4_1_THINKING",
            tier=Tier.BASIC,
            cost=Cost.HIGH,
            display_name="GROK-4.1-THINKING",
            is_image=False,
            is_image_edit=False,
            is_video=False,
        ),
        ModelInfo(
            model_id="grok-4.20-auto",
            grok_model="grok-420",
            model_mode="auto",
            tier=Tier.BASIC,
            cost=Cost.LOW,
            display_name="GROK-4.20-AUTO",
            is_image=False,
            is_image_edit=False,
            is_video=False,
        ),
        ModelInfo(
            model_id="grok-4.20-fast",
            grok_model="grok-420",
            model_mode="fast",
            tier=Tier.BASIC,
            cost=Cost.LOW,
            display_name="GROK-4.20-FAST",
            is_image=False,
            is_image_edit=False,
            is_video=False,
        ),
        ModelInfo(
            model_id="grok-4.20-expert",
            grok_model="grok-420",
            model_mode="expert",
            tier=Tier.BASIC,
            cost=Cost.HIGH,
            display_name="GROK-4.20-EXPERT",
            is_image=False,
            is_image_edit=False,
            is_video=False,
        ),
        ModelInfo(
            model_id="grok-4.20-beta",
            grok_model="grok-420",
            model_mode="auto",
            tier=Tier.BASIC,
            cost=Cost.LOW,
            display_name="GROK-4.20-AUTO",
            is_image=False,
            is_image_edit=False,
            is_video=False,
            public=False,
        ),
        ModelInfo(
            model_id="grok-imagine-1.0",
            grok_model="grok-3",
            model_mode="MODEL_MODE_FAST",
            tier=Tier.BASIC,
            cost=Cost.HIGH,
            display_name="Grok Image",
            description="Image generation model",
            is_image=True,
            is_image_edit=False,
            is_video=False,
        ),
        ModelInfo(
            model_id="grok-imagine-1.0-edit",
            grok_model="imagine-image-edit",
            model_mode="MODEL_MODE_FAST",
            tier=Tier.BASIC,
            cost=Cost.HIGH,
            display_name="Grok Image Edit",
            description="Image edit model",
            is_image=False,
            is_image_edit=True,
            is_video=False,
        ),
        ModelInfo(
            model_id="grok-imagine-1.0-video",
            grok_model="grok-3",
            model_mode="MODEL_MODE_FAST",
            tier=Tier.BASIC,
            cost=Cost.HIGH,
            display_name="Grok Video",
            description="Video generation model",
            is_image=False,
            is_image_edit=False,
            is_video=True,
        ),
    ]

    _map = {m.model_id: m for m in MODELS}

    @classmethod
    def _default_pool_candidates(cls, model_id: str) -> List[str]:
        """Tra ve thu tu pool mac dinh cua mo hinh."""
        model = cls.get(model_id)
        if model and model.tier == Tier.SUPER:
            return ["ssoSuper"]
        # Mo hinh co ban uu tien dung pool basic, neu thieu co the lui ve pool super
        return ["ssoBasic", "ssoSuper"]

    @classmethod
    def _routing_lookup_keys(cls, model_id: str) -> List[str]:
        """Tra ve thu tu tra cuu dinh tuyen pool cua mo hinh, tuong thich voi cac bi danh cu."""
        keys = [model_id]
        if model_id == "grok-4.20-beta":
            keys.append("grok-4.20-auto")
        return keys

    @classmethod
    def _configured_pool_candidates(cls, model_id: str) -> Optional[List[str]]:
        """Doc dinh tuyen pool mo hinh trong cau hinh quan tri."""
        routing = get_config("model_routing.model_pools", {})
        if not isinstance(routing, dict):
            return None

        for key in cls._routing_lookup_keys(model_id):
            value = routing.get(key)
            if isinstance(value, str):
                pool = value.strip()
                if pool:
                    return [pool]
            elif isinstance(value, list):
                pools = [
                    str(item).strip()
                    for item in value
                    if str(item).strip()
                ]
                if pools:
                    return pools
        return None

    @classmethod
    def get(cls, model_id: str) -> Optional[ModelInfo]:
        """Lay thong tin mo hinh"""
        return cls._map.get(model_id)

    @classmethod
    def list(cls) -> list[ModelInfo]:
        """Lay tat ca mo hinh"""
        return [model for model in cls._map.values() if model.public]

    @classmethod
    def valid(cls, model_id: str) -> bool:
        """Mo hinh co hop le hay khong"""
        return model_id in cls._map

    @classmethod
    def to_grok(cls, model_id: str) -> Tuple[str, str]:
        """Chuyen doi sang tham so Grok"""
        model = cls.get(model_id)
        if not model:
            raise ValidationException(f"Invalid model ID: {model_id}")
        return model.grok_model, model.model_mode

    @classmethod
    def pool_for_model(cls, model_id: str) -> str:
        """Chon pool Token theo mo hinh"""
        pools = cls.pool_candidates_for_model(model_id)
        return pools[0] if pools else "ssoBasic"

    @classmethod
    def pool_candidates_for_model(cls, model_id: str) -> List[str]:
        """Tra ve danh sach pool Token kha dung theo thu tu uu tien"""
        configured = cls._configured_pool_candidates(model_id)
        if configured:
            return configured
        return cls._default_pool_candidates(model_id)


__all__ = ["ModelService"]
