from memory_manager import MemoryManager
import time

def test_memory():
    print("Initializing MemoryManager...")
    mm = MemoryManager()
    
    # 1. Test Adding Memory
    print("\n--- Testing Add Memory ---")
    test_content = "The user prefers dark mode for all applications."
    mm.add_memory(test_content, tags=["preferences", "ui"])
    print(f"Added memory: {test_content}")
    
    # 2. Test Retrieval
    print("\n--- Testing Search Memory ---")
    results = mm.search_memories("dark mode")
    if results:
        print(f"Found {len(results)} matches.")
        for mem in results:
            print(f"- {mem['content']} (Tags: {mem['tags']})")
    else:
        print("FAILED: Memory not found.")

    # 3. Test Context Generation
    print("\n--- Testing Context Generation ---")
    context = mm.get_context_string("dark mode")
    print("Generated Context String:")
    print(context)

if __name__ == "__main__":
    test_memory()
