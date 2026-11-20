import os
import sys
sys.path.insert(0, os.path.abspath("."))
import pygame
pygame.init()

from game.rpg.minigames.ir_console import IncidentResponseConsole

os.makedirs("reports", exist_ok=True)
surf = pygame.Surface((1280, 720))
f_head = pygame.font.Font(None, 24)
f_title = pygame.font.Font(None, 18)
f_body = pygame.font.Font(None, 14)

ir = IncidentResponseConsole()
ir.open()

# Tab 2: Network
ir.tab = 'network'
surf.fill((0, 0, 0))
ir.draw(surf, f_head, f_title, f_body)
pygame.image.save(surf, 'reports/ir_tab2_before.png')
ir.isolate_host()
surf.fill((0, 0, 0))
ir.draw(surf, f_head, f_title, f_body)
pygame.image.save(surf, 'reports/ir_tab2_after.png')

# Tab 3: Sandbox
ir.tab = 'sandbox'
surf.fill((0, 0, 0))
ir.draw(surf, f_head, f_title, f_body)
pygame.image.save(surf, 'reports/ir_tab3_before.png')
ir.kill_process()
ir.quarantine_file()
surf.fill((0, 0, 0))
ir.draw(surf, f_head, f_title, f_body)
pygame.image.save(surf, 'reports/ir_tab3_after.png')

# Tab 4: Backup
ir.tab = 'backup'
ir.select_backup('BK-002')
surf.fill((0, 0, 0))
ir.draw(surf, f_head, f_title, f_body)
pygame.image.save(surf, 'reports/ir_tab4_before.png')

print("All CD-05 visual test screenshots generated successfully!")
