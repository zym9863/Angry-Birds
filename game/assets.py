from __future__ import annotations

from pathlib import Path

import pygame

from game.levels import BirdKind, Material
from game.settings import BACKGROUND_PATH, HEIGHT, WIDTH

ROOT = Path(__file__).resolve().parents[1]


class AssetLibrary:
    def __init__(self) -> None:
        self.background = self._load_background()
        self.birds = {
            "round": self._load_sprite("bird_round.png", (58, 58)),
            "dash": self._load_sprite("bird_dash.png", (58, 58)),
            "split": self._load_sprite("bird_split.png", (58, 58)),
        }
        self.fragments = {
            "split": self._load_sprite("bird_split.png", (34, 34)),
        }
        self.target = self._load_sprite("target_blob.png", (58, 58))
        self.blocks = {
            "wood": self._load_sprite("block_wood.png", (120, 40)),
            "stone": self._load_sprite("block_stone.png", (120, 40)),
        }

    def bird(self, kind: BirdKind, fragment: bool = False) -> pygame.Surface:
        if fragment and kind in self.fragments:
            return self.fragments[kind]
        return self.birds[kind]

    def block(self, material: Material, size: tuple[int, int]) -> pygame.Surface:
        source = self.blocks[material]
        return pygame.transform.smoothscale(source, size)

    def _load_background(self) -> pygame.Surface:
        path = ROOT / BACKGROUND_PATH
        if path.exists():
            image = pygame.image.load(str(path)).convert()
            return pygame.transform.smoothscale(image, (WIDTH, HEIGHT))
        return self._fallback_background()

    def _load_sprite(self, filename: str, size: tuple[int, int]) -> pygame.Surface:
        path = ROOT / "assets" / "sprites" / filename
        if path.exists():
            image = pygame.image.load(str(path)).convert_alpha()
            return pygame.transform.smoothscale(image, size)
        return self._fallback_sprite(size)

    @staticmethod
    def _fallback_sprite(size: tuple[int, int]) -> pygame.Surface:
        surface = pygame.Surface(size, pygame.SRCALPHA)
        pygame.draw.ellipse(surface, (240, 210, 74), surface.get_rect())
        pygame.draw.ellipse(surface, (255, 255, 255), surface.get_rect(), 2)
        return surface

    @staticmethod
    def _fallback_background() -> pygame.Surface:
        surface = pygame.Surface((WIDTH, HEIGHT))
        surface.fill((116, 205, 235))
        pygame.draw.rect(surface, (87, 176, 92), (0, HEIGHT - 110, WIDTH, 110))
        return surface

