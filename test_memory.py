from services.memory_service import MemoryService


memory = MemoryService()

print("Testing SARA memory...")

print()

print(memory.remember(
    "favorite game",
    "Marvel Rivals"
))

print()

print("Saved memory:")
print(memory.get_all())

print()

print("Recall favorite game:")
print(memory.recall("favorite game"))

print()

print("Memory test complete.")
