from __future__ import annotations

import math
from dataclasses import dataclass

import pygame
import pymunk
from pymunk import Vec2d

from game.assets import AssetLibrary
from game.entities import Bird, Block, CollisionType, Target, build_level, create_bird, create_space
from game.levels import LEVELS, BirdKind, validate_levels
from game.settings import (
    BIRD_RADIUS,
    FPS,
    GROUND_Y,
    HEIGHT,
    LAUNCH_POWER,
    MAX_PULL_DISTANCE,
    PHYSICS_STEPS,
    SLING_ANCHOR,
    TARGET_RADIUS,
    WIDTH,
)


@dataclass
class Particle:
    position: Vec2d
    velocity: Vec2d
    color: tuple[int, int, int]
    life: float
    radius: float


class SkySlingersGame:
    def __init__(self) -> None:
        validate_levels()
        pygame.init()
        pygame.display.set_caption("Sky Slingers")
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        self.clock = pygame.time.Clock()
        self.assets = AssetLibrary()
        self.font_title = self._font(30)
        self.font_ui = self._font(22)
        self.font_small = self._font(16)
        self.running = True
        self.level_index = 0
        self.load_level(0)

    def _font(self, size: int) -> pygame.font.Font:
        names = ("microsoftyahei", "simhei", "noto sans cjk sc", "arialunicode")
        font_path = next((pygame.font.match_font(name) for name in names if pygame.font.match_font(name)), None)
        return pygame.font.Font(font_path, size)

    def load_level(self, index: int) -> None:
        self.level_index = index % len(LEVELS)
        self.level = LEVELS[self.level_index]
        self.space = create_space()
        self.objects = build_level(self.space, self.level)
        self.bird_queue: list[BirdKind] = list(self.level.birds)
        self.active_birds: list[Bird] = []
        self.pending_remove_blocks: list[Block] = []
        self.pending_remove_targets: list[Target] = []
        self.particles: list[Particle] = []
        self.score = 0
        self.bonus_awarded = False
        self.state = "ready"
        self.drag_position = Vec2d(*SLING_ANCHOR)
        self.launch_elapsed = 0.0
        self.settle_timer = 0.0
        self.level_time = 0.0
        self.message = ""
        self._install_collision_handlers()

    def _install_collision_handlers(self) -> None:
        self.space.on_collision(CollisionType.BIRD, CollisionType.TARGET, post_solve=self._target_collision)
        self.space.on_collision(CollisionType.BLOCK, CollisionType.TARGET, post_solve=self._target_collision)
        self.space.on_collision(CollisionType.GROUND, CollisionType.TARGET, post_solve=self._target_collision)
        self.space.on_collision(CollisionType.BIRD, CollisionType.BLOCK, post_solve=self._block_collision)
        self.space.on_collision(CollisionType.BLOCK, CollisionType.BLOCK, post_solve=self._block_collision)
        self.space.on_collision(CollisionType.BLOCK, CollisionType.GROUND, post_solve=self._block_collision)

    def _target_collision(self, arbiter: pymunk.Arbiter, _space: pymunk.Space, _data: object) -> None:
        if self.level_time < 1.15:
            return
        impulse = arbiter.total_impulse.length
        if impulse < 95:
            return
        for shape in arbiter.shapes:
            target = self._target_for_shape(shape)
            if target and target.alive:
                target.health -= (impulse - 85) * 0.09
                if target.health <= 0:
                    if target not in self.pending_remove_targets:
                        self.pending_remove_targets.append(target)

    def _block_collision(self, arbiter: pymunk.Arbiter, _space: pymunk.Space, _data: object) -> None:
        if self.level_time < 0.9:
            return
        impulse = arbiter.total_impulse.length
        if impulse < 340:
            return
        for shape in arbiter.shapes:
            block = self._block_for_shape(shape)
            if block:
                block.health -= (impulse - 310) * 0.024
                if block.health <= 0:
                    if block not in self.pending_remove_blocks:
                        self.pending_remove_blocks.append(block)

    def _target_for_shape(self, shape: pymunk.Shape) -> Target | None:
        return next((target for target in self.objects.targets if target.shape is shape), None)

    def _block_for_shape(self, shape: pymunk.Shape) -> Block | None:
        return next((block for block in self.objects.blocks if block.shape is shape), None)

    def run(self) -> None:
        while self.running:
            dt = self.clock.tick(FPS) / 1000
            self.handle_events()
            self.update(dt)
            self.draw()
        pygame.quit()

    def handle_events(self) -> None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.running = False
                elif event.key == pygame.K_r:
                    self.load_level(self.level_index)
                elif event.key == pygame.K_n and self.state == "won":
                    self.load_level(self.level_index + 1)
                elif event.key == pygame.K_SPACE:
                    self.activate_skill()
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                self._mouse_down(Vec2d(*event.pos))
            elif event.type == pygame.MOUSEMOTION and self.state == "dragging":
                self.drag_position = self._clamped_drag_position(Vec2d(*event.pos))
            elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                self._mouse_up()

    def _mouse_down(self, position: Vec2d) -> None:
        if self.state == "ready" and self.bird_queue:
            if position.get_distance(Vec2d(*SLING_ANCHOR)) <= BIRD_RADIUS + 24:
                self.state = "dragging"
                self.drag_position = self._clamped_drag_position(position)
        elif self.state == "flying":
            self.activate_skill()

    def _mouse_up(self) -> None:
        if self.state != "dragging":
            return
        anchor = Vec2d(*SLING_ANCHOR)
        pull = anchor - self.drag_position
        if pull.length < 10:
            self.state = "ready"
            self.drag_position = anchor
            return
        kind = self.bird_queue.pop(0)
        velocity = pull * LAUNCH_POWER
        bird = create_bird(self.space, kind, self.drag_position, velocity)
        self.active_birds.append(bird)
        self.state = "flying"
        self.launch_elapsed = 0.0
        self.settle_timer = 0.0

    def _clamped_drag_position(self, position: Vec2d) -> Vec2d:
        anchor = Vec2d(*SLING_ANCHOR)
        offset = position - anchor
        if offset.length > MAX_PULL_DISTANCE:
            offset = offset.normalized() * MAX_PULL_DISTANCE
        if offset.x > 42:
            offset.x = 42
        return anchor + offset

    def activate_skill(self) -> None:
        if self.state != "flying":
            return
        bird = next((item for item in self.active_birds if not item.skill_used and not item.is_fragment), None)
        if bird is None:
            return
        bird.skill_used = True
        if bird.kind == "dash":
            direction = bird.body.velocity.normalized() if bird.body.velocity.length > 1 else Vec2d(1, -0.2)
            bird.body.apply_impulse_at_local_point(direction * 2400)
            self._burst(bird.body.position, (255, 205, 74), 8)
        elif bird.kind == "split":
            base_velocity = Vec2d(*bird.body.velocity)
            offsets = (Vec2d(-8, -14), Vec2d(-8, 14))
            impulses = (Vec2d(120, -220), Vec2d(150, 210))
            for offset, impulse in zip(offsets, impulses):
                fragment = create_bird(
                    self.space,
                    "split",
                    bird.body.position + offset,
                    base_velocity + impulse,
                    radius=15,
                    is_fragment=True,
                )
                fragment.skill_used = True
                self.active_birds.append(fragment)
            self._burst(bird.body.position, (95, 218, 238), 12)
        else:
            bird.body.apply_impulse_at_local_point(Vec2d(0, -900))
            self._burst(bird.body.position, (255, 117, 81), 7)

    def update(self, dt: float) -> None:
        self.level_time += dt
        for _ in range(PHYSICS_STEPS):
            self.space.step(dt / PHYSICS_STEPS)
        self._damage_unstable_targets(dt)
        self._remove_destroyed()
        self._update_particles(dt)
        self._remove_offscreen_birds()
        if self.state == "flying":
            self.launch_elapsed += dt
            stable = self.launch_elapsed > 1.35 and self._world_is_stable()
            self.settle_timer = self.settle_timer + dt if stable else 0.0
            if self.launch_elapsed > 8.5 or self.settle_timer > 1.0:
                self._clear_active_birds()
                self._resolve_after_shot()
        elif self.state in {"ready", "dragging"} and not self._alive_targets():
            self._win_level()

    def _remove_destroyed(self) -> None:
        for target in list(self.pending_remove_targets):
            if target.alive:
                target.alive = False
                self.score += 5000
                self._burst(target.body.position, (98, 234, 176), 18)
                self._safe_remove(target.body, target.shape)
        self.pending_remove_targets.clear()

        for block in list(self.pending_remove_blocks):
            if block in self.objects.blocks:
                if not block.score_awarded:
                    self.score += 450 if block.material == "wood" else 700
                    block.score_awarded = True
                self._burst(block.body.position, (194, 138, 80) if block.material == "wood" else (150, 159, 166), 6)
                self._safe_remove(block.body, block.shape)
                self.objects.blocks.remove(block)
        self.pending_remove_blocks.clear()

    def _damage_unstable_targets(self, dt: float) -> None:
        if self.level_time < 1.2:
            return
        for target in self.objects.targets:
            if not target.alive:
                continue
            if target.body.velocity.length > 230 or abs(target.body.angular_velocity) > 4.2:
                target.health -= 55 * dt
                if target.health <= 0 and target not in self.pending_remove_targets:
                    self.pending_remove_targets.append(target)

    def _safe_remove(self, *items: object) -> None:
        for item in items:
            if item in self.space.bodies or item in self.space.shapes:
                self.space.remove(item)

    def _update_particles(self, dt: float) -> None:
        for particle in self.particles:
            particle.life -= dt
            particle.velocity += Vec2d(0, 740) * dt
            particle.position += particle.velocity * dt
        self.particles = [particle for particle in self.particles if particle.life > 0]

    def _remove_offscreen_birds(self) -> None:
        for bird in list(self.active_birds):
            pos = bird.body.position
            if pos.x < -240 or pos.x > WIDTH + 320 or pos.y > HEIGHT + 240:
                self._safe_remove(bird.body, bird.shape)
                self.active_birds.remove(bird)

    def _clear_active_birds(self) -> None:
        for bird in list(self.active_birds):
            self._safe_remove(bird.body, bird.shape)
        self.active_birds.clear()

    def _resolve_after_shot(self) -> None:
        if not self._alive_targets():
            self._win_level()
        elif not self.bird_queue:
            self.state = "lost"
            self.message = "挑战失败"
        else:
            self.state = "ready"
            self.drag_position = Vec2d(*SLING_ANCHOR)

    def _win_level(self) -> None:
        if not self.bonus_awarded:
            self.score += len(self.bird_queue) * 1200
            self.bonus_awarded = True
        self.state = "won"
        self.message = "关卡完成"

    def _world_is_stable(self) -> bool:
        bodies = [block.body for block in self.objects.blocks]
        bodies += [target.body for target in self.objects.targets if target.alive]
        bodies += [bird.body for bird in self.active_birds]
        return all(body.velocity.length <= 22 and abs(body.angular_velocity) <= 1.1 for body in bodies)

    def _alive_targets(self) -> list[Target]:
        return [target for target in self.objects.targets if target.alive]

    def _stars(self) -> int:
        stars = 0
        for threshold in self.level.star_scores:
            if self.score >= threshold:
                stars += 1
        return max(1 if self.state == "won" else 0, stars)

    def _burst(self, position: Vec2d, color: tuple[int, int, int], count: int) -> None:
        for index in range(count):
            angle = (index / max(1, count)) * math.tau
            speed = 90 + (index % 5) * 34
            self.particles.append(
                Particle(
                    position=Vec2d(*position),
                    velocity=Vec2d(math.cos(angle) * speed, math.sin(angle) * speed - 90),
                    color=color,
                    life=0.55 + (index % 3) * 0.12,
                    radius=3 + (index % 3),
                )
            )

    def draw(self) -> None:
        self.screen.blit(self.assets.background, (0, 0))
        self._draw_ground_overlay()
        self._draw_slingshot(back=True)
        if self.state == "dragging":
            self._draw_trajectory()
        if self.state in {"ready", "dragging"}:
            self._draw_sling_bands(self.drag_position)
        self._draw_blocks()
        self._draw_targets()
        self._draw_birds()
        if self.state in {"ready", "dragging"}:
            self._draw_ready_bird()
        self._draw_slingshot(back=False)
        self._draw_particles()
        self._draw_ui()
        if self.state in {"won", "lost"}:
            self._draw_end_panel()
        pygame.display.flip()

    def _draw_ground_overlay(self) -> None:
        pygame.draw.rect(self.screen, (79, 164, 87), (0, GROUND_Y + 4, WIDTH, HEIGHT - GROUND_Y))
        pygame.draw.line(self.screen, (240, 214, 129), (0, GROUND_Y), (WIDTH, GROUND_Y), 6)

    def _draw_slingshot(self, back: bool) -> None:
        anchor = Vec2d(*SLING_ANCHOR)
        if back:
            pygame.draw.line(self.screen, (84, 55, 41), (anchor.x - 14, anchor.y + 92), (anchor.x - 9, anchor.y - 18), 17)
            pygame.draw.line(self.screen, (84, 55, 41), (anchor.x + 17, anchor.y + 92), (anchor.x + 10, anchor.y - 26), 17)
        else:
            pygame.draw.line(self.screen, (113, 71, 43), (anchor.x, anchor.y + 112), (anchor.x, anchor.y + 34), 19)
            pygame.draw.circle(self.screen, (143, 89, 45), (anchor.x, anchor.y + 34), 18)

    def _draw_sling_bands(self, bird_position: Vec2d) -> None:
        anchor = Vec2d(*SLING_ANCHOR)
        left = anchor + Vec2d(-20, -24)
        right = anchor + Vec2d(20, -26)
        pygame.draw.line(self.screen, (84, 48, 41), left, bird_position, 7)
        pygame.draw.line(self.screen, (84, 48, 41), right, bird_position, 7)

    def _draw_trajectory(self) -> None:
        anchor = Vec2d(*SLING_ANCHOR)
        velocity = (anchor - self.drag_position) * LAUNCH_POWER
        for index in range(1, 20):
            t = index * 0.105
            x = self.drag_position.x + velocity.x * t
            y = self.drag_position.y + velocity.y * t + 0.5 * 960 * t * t
            if y > GROUND_Y:
                break
            radius = max(2, 7 - index // 4)
            pygame.draw.circle(self.screen, (255, 247, 188), (int(x), int(y)), radius)

    def _draw_ready_bird(self) -> None:
        if not self.bird_queue:
            return
        kind = self.bird_queue[0]
        sprite = self.assets.bird(kind)
        rect = sprite.get_rect(center=(round(self.drag_position.x), round(self.drag_position.y)))
        self.screen.blit(sprite, rect)

    def _draw_birds(self) -> None:
        for bird in self.active_birds:
            sprite = self.assets.bird(bird.kind, fragment=bird.is_fragment)
            angle = -math.degrees(bird.body.angle)
            rotated = pygame.transform.rotozoom(sprite, angle, bird.radius / BIRD_RADIUS)
            rect = rotated.get_rect(center=(round(bird.body.position.x), round(bird.body.position.y)))
            self.screen.blit(rotated, rect)

    def _draw_blocks(self) -> None:
        for block in self.objects.blocks:
            width = max(8, int(block.spec.width))
            height = max(8, int(block.spec.height))
            sprite = self.assets.block(block.material, (width, height))
            rotated = pygame.transform.rotate(sprite, -math.degrees(block.body.angle))
            rect = rotated.get_rect(center=(round(block.body.position.x), round(block.body.position.y)))
            self.screen.blit(rotated, rect)
            if block.health < (55 if block.material == "wood" else 115):
                pygame.draw.line(self.screen, (72, 54, 42), rect.topleft, rect.bottomright, 2)

    def _draw_targets(self) -> None:
        for target in self.objects.targets:
            if not target.alive:
                continue
            sprite = self.assets.target
            rotated = pygame.transform.rotate(sprite, -math.degrees(target.body.angle))
            rect = rotated.get_rect(center=(round(target.body.position.x), round(target.body.position.y)))
            self.screen.blit(rotated, rect)
            if target.health < 64:
                pygame.draw.arc(self.screen, (255, 255, 255), rect.inflate(-10, -10), 0, math.pi, 2)

    def _draw_particles(self) -> None:
        for particle in self.particles:
            alpha = max(0, min(255, int(255 * particle.life)))
            color = (*particle.color, alpha)
            surface = pygame.Surface((16, 16), pygame.SRCALPHA)
            pygame.draw.circle(surface, color, (8, 8), int(particle.radius))
            self.screen.blit(surface, (particle.position.x - 8, particle.position.y - 8))

    def _draw_ui(self) -> None:
        panel = pygame.Surface((WIDTH, 72), pygame.SRCALPHA)
        panel.fill((20, 32, 42, 134))
        self.screen.blit(panel, (0, 0))
        self._text(f"{self.level_index + 1}/{len(LEVELS)}  {self.level.name}", (28, 20), self.font_ui, (255, 250, 224))
        self._text(f"分数 {self.score:05d}", (360, 20), self.font_ui, (255, 235, 150))
        self._draw_queue()
        if self.state == "dragging":
            self._text("蓄力中", (1115, 20), self.font_ui, (255, 247, 188))
        elif self.state == "flying":
            self._text("飞行中", (1115, 20), self.font_ui, (188, 242, 255))

    def _draw_queue(self) -> None:
        x = 585
        self._text("队列", (x, 23), self.font_small, (229, 241, 224))
        for index, kind in enumerate(self.bird_queue[:5]):
            sprite = pygame.transform.smoothscale(self.assets.bird(kind), (36, 36))
            self.screen.blit(sprite, (x + 52 + index * 42, 18))

    def _draw_end_panel(self) -> None:
        panel = pygame.Surface((470, 210), pygame.SRCALPHA)
        panel.fill((28, 37, 45, 222))
        rect = panel.get_rect(center=(WIDTH // 2, HEIGHT // 2))
        self.screen.blit(panel, rect)
        title_color = (255, 236, 135) if self.state == "won" else (255, 151, 128)
        self._text(self.message, (rect.x + 38, rect.y + 34), self.font_title, title_color)
        if self.state == "won":
            stars = "★" * self._stars() + "☆" * (3 - self._stars())
            self._text(stars, (rect.x + 38, rect.y + 88), self.font_title, (255, 225, 92))
            self._text("N 下一关    R 重开", (rect.x + 38, rect.y + 150), self.font_ui, (224, 244, 232))
        else:
            self._text("R 重开当前关卡", (rect.x + 38, rect.y + 106), self.font_ui, (224, 244, 232))

    def _text(
        self,
        value: str,
        position: tuple[int, int],
        font: pygame.font.Font,
        color: tuple[int, int, int],
    ) -> None:
        rendered = font.render(value, True, color)
        self.screen.blit(rendered, position)


def run() -> None:
    SkySlingersGame().run()
