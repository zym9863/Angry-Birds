from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

BirdKind = Literal["round", "dash", "split"]
Material = Literal["wood", "stone"]


@dataclass(frozen=True)
class BlockSpec:
    x: float
    y: float
    width: float
    height: float
    angle: float = 0.0
    material: Material = "wood"


@dataclass(frozen=True)
class TargetSpec:
    x: float
    y: float


@dataclass(frozen=True)
class LevelSpec:
    name: str
    birds: tuple[BirdKind, ...]
    blocks: tuple[BlockSpec, ...]
    targets: tuple[TargetSpec, ...]
    star_scores: tuple[int, int, int]


LEVELS: tuple[LevelSpec, ...] = (
    LevelSpec(
        name="晨风练习场",
        birds=("round", "round", "dash"),
        targets=(TargetSpec(855, 566),),
        blocks=(
            BlockSpec(820, 574, 38, 96),
            BlockSpec(890, 574, 38, 96),
            BlockSpec(855, 514, 118, 28),
        ),
        star_scores=(6000, 9000, 12000),
    ),
    LevelSpec(
        name="木塔前哨",
        birds=("round", "dash", "round"),
        targets=(TargetSpec(812, 566), TargetSpec(972, 566)),
        blocks=(
            BlockSpec(785, 573, 34, 98),
            BlockSpec(840, 573, 34, 98),
            BlockSpec(812, 512, 110, 26),
            BlockSpec(945, 573, 34, 98),
            BlockSpec(1000, 573, 34, 98),
            BlockSpec(972, 512, 110, 26),
            BlockSpec(892, 462, 145, 26, angle=-8),
        ),
        star_scores=(9000, 13000, 17000),
    ),
    LevelSpec(
        name="石门峡谷",
        birds=("dash", "round", "split", "round"),
        targets=(TargetSpec(874, 566), TargetSpec(1046, 566)),
        blocks=(
            BlockSpec(842, 578, 36, 88, material="stone"),
            BlockSpec(906, 578, 36, 88, material="stone"),
            BlockSpec(874, 523, 124, 30, material="stone"),
            BlockSpec(1014, 578, 36, 88),
            BlockSpec(1078, 578, 36, 88),
            BlockSpec(1046, 523, 124, 30),
            BlockSpec(960, 472, 148, 28),
            BlockSpec(960, 430, 30, 74),
        ),
        star_scores=(12000, 17000, 22000),
    ),
    LevelSpec(
        name="双层栈桥",
        birds=("round", "split", "dash", "round"),
        targets=(TargetSpec(806, 566), TargetSpec(936, 478), TargetSpec(1064, 566)),
        blocks=(
            BlockSpec(770, 574, 34, 96),
            BlockSpec(842, 574, 34, 96),
            BlockSpec(806, 512, 132, 26),
            BlockSpec(900, 486, 34, 94),
            BlockSpec(972, 486, 34, 94),
            BlockSpec(936, 424, 132, 26),
            BlockSpec(1028, 574, 34, 96, material="stone"),
            BlockSpec(1100, 574, 34, 96, material="stone"),
            BlockSpec(1064, 512, 132, 26, material="stone"),
            BlockSpec(936, 564, 230, 24, angle=0),
        ),
        star_scores=(16000, 22000, 29000),
    ),
    LevelSpec(
        name="黄昏要塞",
        birds=("split", "dash", "round", "split", "round"),
        targets=(TargetSpec(790, 566), TargetSpec(918, 512), TargetSpec(1038, 566), TargetSpec(1120, 486)),
        blocks=(
            BlockSpec(755, 578, 38, 88, material="stone"),
            BlockSpec(825, 578, 38, 88, material="stone"),
            BlockSpec(790, 523, 132, 30, material="stone"),
            BlockSpec(884, 524, 34, 94),
            BlockSpec(952, 524, 34, 94),
            BlockSpec(918, 462, 126, 26),
            BlockSpec(1002, 578, 34, 88),
            BlockSpec(1074, 578, 34, 88),
            BlockSpec(1038, 522, 132, 26),
            BlockSpec(1086, 496, 34, 82, material="stone"),
            BlockSpec(1154, 496, 34, 82, material="stone"),
            BlockSpec(1120, 440, 128, 30, material="stone"),
            BlockSpec(956, 386, 260, 26, angle=-5),
        ),
        star_scores=(22000, 30000, 39000),
    ),
)


def validate_levels() -> None:
    allowed_birds = {"round", "dash", "split"}
    for level in LEVELS:
        if not level.birds:
            raise ValueError(f"{level.name} must provide at least one bird")
        if not level.targets:
            raise ValueError(f"{level.name} must provide at least one target")
        if set(level.birds) - allowed_birds:
            raise ValueError(f"{level.name} has an unknown bird type")
        if tuple(sorted(level.star_scores)) != level.star_scores:
            raise ValueError(f"{level.name} star score thresholds must be ascending")

