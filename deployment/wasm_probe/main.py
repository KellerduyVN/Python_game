"""Minimal pygame-ce and pygbag compatibility probe required before the game build."""
import asyncio
import pygame


async def main():
    pygame.init()
    screen = pygame.display.set_mode((640, 360))
    pygame.display.set_caption("CYBERGUARD WASM PROBE")
    font = pygame.font.SysFont("segoeui", 24, bold=True)
    alive = True
    while alive:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                alive = False
        screen.fill((7, 14, 29))
        screen.blit(font.render("Pygame CE + pygbag / WASM", True, (0, 212, 255)), (60, 150))
        pygame.display.flip()
        await asyncio.sleep(0)
    pygame.quit()


asyncio.run(main())
