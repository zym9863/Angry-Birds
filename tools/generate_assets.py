from __future__ import annotations

from pathlib import Path

import pygame

ROOT = Path(__file__).resolve().parents[1]
SPRITES = ROOT / "assets" / "sprites"


def save(surface: pygame.Surface, filename: str, size: tuple[int, int]) -> None:
    final = pygame.transform.smoothscale(surface, size)
    pygame.image.save(final, str(SPRITES / filename))


def canvas(size: int = 256) -> pygame.Surface:
    return pygame.Surface((size, size), pygame.SRCALPHA)


def bird(filename: str, body: tuple[int, int, int], wing: tuple[int, int, int], beak: tuple[int, int, int]) -> None:
    surface = canvas()
    pygame.draw.ellipse(surface, (*body, 255), (38, 52, 176, 154))
    pygame.draw.ellipse(surface, (*wing, 255), (42, 126, 74, 52))
    pygame.draw.polygon(surface, (*beak, 255), ((182, 113), (228, 127), (181, 142)))
    pygame.draw.circle(surface, (255, 255, 255), (142, 98), 19)
    pygame.draw.circle(surface, (40, 49, 54), (148, 101), 8)
    pygame.draw.circle(surface, (255, 255, 255), (151, 98), 3)
    pygame.draw.arc(surface, (68, 55, 51), (112, 74, 54, 36), 3.3, 5.6, 6)
    pygame.draw.polygon(surface, (*wing, 255), ((76, 42), (112, 62), (64, 68)))
    pygame.draw.circle(surface, (255, 244, 171, 150), (92, 91), 28)
    save(surface, filename, (96, 96))


def target() -> None:
    surface = canvas()
    pygame.draw.ellipse(surface, (69, 193, 151, 255), (42, 55, 172, 154))
    pygame.draw.ellipse(surface, (43, 147, 126, 255), (56, 133, 142, 55))
    pygame.draw.polygon(surface, (96, 215, 160, 255), ((122, 54), (101, 18), (135, 39), (161, 14), (151, 55)))
    pygame.draw.circle(surface, (255, 255, 255), (104, 105), 18)
    pygame.draw.circle(surface, (255, 255, 255), (153, 105), 18)
    pygame.draw.circle(surface, (40, 58, 62), (109, 108), 7)
    pygame.draw.circle(surface, (40, 58, 62), (148, 108), 7)
    pygame.draw.arc(surface, (31, 91, 88), (98, 128, 61, 36), 0.1, 3.05, 6)
    pygame.draw.circle(surface, (255, 225, 116), (73, 82), 9)
    save(surface, "target_blob.png", (96, 96))


def block(filename: str, base: tuple[int, int, int], stripe: tuple[int, int, int]) -> None:
    surface = pygame.Surface((300, 100), pygame.SRCALPHA)
    rect = pygame.Rect(10, 12, 280, 76)
    pygame.draw.rect(surface, (*base, 255), rect, border_radius=14)
    pygame.draw.rect(surface, (80, 62, 50, 150), rect, width=5, border_radius=14)
    for x in range(32, 280, 54):
        pygame.draw.line(surface, (*stripe, 210), (x, 18), (x - 24, 84), 4)
    pygame.draw.line(surface, (255, 246, 204, 100), (28, 28), (260, 28), 4)
    save(surface, filename, (150, 50))


def main() -> None:
    SPRITES.mkdir(parents=True, exist_ok=True)
    pygame.init()
    bird("bird_round.png", (236, 91, 71), (190, 52, 67), (255, 198, 74))
    bird("bird_dash.png", (246, 192, 65), (220, 119, 54), (255, 101, 72))
    bird("bird_split.png", (82, 197, 223), (55, 139, 204), (255, 215, 89))
    target()
    block("block_wood.png", (180, 121, 67), (124, 78, 44))
    block("block_stone.png", (147, 157, 164), (97, 106, 118))
    pygame.quit()


if __name__ == "__main__":
    main()

