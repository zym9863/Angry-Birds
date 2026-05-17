from __future__ import annotations

from dataclasses import dataclass
from enum import IntEnum

import pymunk
from pymunk import Vec2d

from game.levels import BlockSpec, BirdKind, LevelSpec, Material, TargetSpec
from game.settings import BIRD_RADIUS, GRAVITY, GROUND_Y, TARGET_RADIUS, WIDTH, WORLD_DAMPING


class CollisionType(IntEnum):
    GROUND = 1
    BIRD = 2
    BLOCK = 3
    TARGET = 4


@dataclass
class Bird:
    kind: BirdKind
    body: pymunk.Body
    shape: pymunk.Circle
    radius: float = BIRD_RADIUS
    skill_used: bool = False
    is_fragment: bool = False


@dataclass
class Block:
    spec: BlockSpec
    body: pymunk.Body
    shape: pymunk.Poly
    health: float
    score_awarded: bool = False

    @property
    def material(self) -> Material:
        return self.spec.material


@dataclass
class Target:
    spec: TargetSpec
    body: pymunk.Body
    shape: pymunk.Circle
    health: float = 110.0
    alive: bool = True


@dataclass
class LevelObjects:
    ground: pymunk.Segment
    blocks: list[Block]
    targets: list[Target]


def create_space() -> pymunk.Space:
    space = pymunk.Space()
    space.gravity = GRAVITY
    space.damping = WORLD_DAMPING
    space.sleep_time_threshold = 0.45
    space.idle_speed_threshold = 18
    return space


def add_ground(space: pymunk.Space) -> pymunk.Segment:
    ground = pymunk.Segment(space.static_body, (-200, GROUND_Y), (WIDTH + 360, GROUND_Y), 7)
    ground.friction = 1.3
    ground.elasticity = 0.28
    ground.collision_type = CollisionType.GROUND
    space.add(ground)
    return ground


def create_bird(
    space: pymunk.Space,
    kind: BirdKind,
    position: tuple[float, float] | Vec2d,
    velocity: tuple[float, float] | Vec2d = (0, 0),
    radius: float = BIRD_RADIUS,
    is_fragment: bool = False,
) -> Bird:
    mass_by_kind = {"round": 4.0, "dash": 3.2, "split": 3.4}
    mass = mass_by_kind[kind] * (radius / BIRD_RADIUS) ** 2
    moment = pymunk.moment_for_circle(mass, 0, radius)
    body = pymunk.Body(mass, moment)
    body.position = Vec2d(*position)
    body.velocity = Vec2d(*velocity)
    shape = pymunk.Circle(body, radius)
    shape.friction = 0.8
    shape.elasticity = 0.42
    shape.collision_type = CollisionType.BIRD
    space.add(body, shape)
    return Bird(kind=kind, body=body, shape=shape, radius=radius, is_fragment=is_fragment)


def create_block(space: pymunk.Space, spec: BlockSpec) -> Block:
    material_data = {
        "wood": {"density": 0.0019, "health": 76.0, "friction": 0.92, "elasticity": 0.18},
        "stone": {"density": 0.0034, "health": 150.0, "friction": 1.05, "elasticity": 0.10},
    }
    data = material_data[spec.material]
    mass = max(1.4, spec.width * spec.height * data["density"])
    moment = pymunk.moment_for_box(mass, (spec.width, spec.height))
    body = pymunk.Body(mass, moment)
    body.position = (spec.x, spec.y)
    body.angle = spec.angle * 3.141592653589793 / 180
    shape = pymunk.Poly.create_box(body, (spec.width, spec.height))
    shape.friction = data["friction"]
    shape.elasticity = data["elasticity"]
    shape.collision_type = CollisionType.BLOCK
    space.add(body, shape)
    return Block(spec=spec, body=body, shape=shape, health=data["health"])


def create_target(space: pymunk.Space, spec: TargetSpec) -> Target:
    mass = 2.7
    moment = pymunk.moment_for_circle(mass, 0, TARGET_RADIUS)
    body = pymunk.Body(mass, moment)
    body.position = (spec.x, spec.y)
    shape = pymunk.Circle(body, TARGET_RADIUS)
    shape.friction = 0.75
    shape.elasticity = 0.18
    shape.collision_type = CollisionType.TARGET
    space.add(body, shape)
    return Target(spec=spec, body=body, shape=shape)


def build_level(space: pymunk.Space, level: LevelSpec) -> LevelObjects:
    ground = add_ground(space)
    blocks = [create_block(space, block_spec) for block_spec in level.blocks]
    targets = [create_target(space, target_spec) for target_spec in level.targets]
    return LevelObjects(ground=ground, blocks=blocks, targets=targets)

