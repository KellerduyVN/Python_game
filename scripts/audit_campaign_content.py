import sys
sys.path.insert(0, ".")
import pygame
pygame.init()
from game.rpg.scene import RPGScene
import json

print("=====================================================================")
print("           DETAILED CONTENT AUDIT OF 5 RPG CAMPAIGNS                 ")
print("=====================================================================")

for cid in ['phishing', 'account', 'impersonation', 'wifi', 'data-crisis']:
    scene = RPGScene(campaign_id=cid)
    quest = scene.quest_mgr.active_quest
    npcs = list(scene.npc_mgr.npcs.keys())
    props = [p.prop_id for p in scene.world.current_room.props]
    print(f"\n>>> CAMPAIGN: {cid.upper()} <<<")
    print(f"Room: {scene.world.current_room_id}")
    print(f"NPCs present: {npcs}")
    print(f"Props in room: {props}")
    if quest:
        print(f"Quest: {quest.title} (ID: {quest.quest_id}, Category: {quest.category})")
        print(f"Description: {quest.description}")
        print(f"Objectives ({len(quest.objectives)}):")
        for i, obj in enumerate(quest.objectives):
            print(f"  [{i+1}] {obj.description} | Target NPC: {obj.target_npc} | Target Prop: {obj.target_prop}")
    
    # Dialogues
    print("Dialogues:")
    for nid, npc in scene.npc_mgr.npcs.items():
        scene.handle_npc_interaction(npc)
        if scene.dialogue.is_active:
            print(f"  NPC '{nid}' ({len(scene.dialogue.current_tree)} nodes):")
            for node_id, node in scene.dialogue.current_tree.items():
                choice_str = ", ".join([f"'{c.text}' -> {c.next_node_id}" for c in node.choices])
                print(f"    - [{node_id}] {node.speaker_name}: \"{node.text}\"")
                print(f"      Choices: {choice_str}")
            scene.dialogue.close()

    # Decisions
    print("Decisions available in make_decision:")
    scene.make_decision(0) # test dummy call to check actions
    # Look up actions table in scene
    # We can inspect the actions dictionary from make_decision
print("\nAudit completed.")
