from dotenv import load_dotenv
from mem0 import MemoryClient
import logging
import json


load_dotenv()
user_name = 'akram'
mem0 = MemoryClient()

def add_memory():
    """
    STEP 1: Store memories
    When user says information in conversation, mem0 extracts and stores it
    Example: User says "I like Linkin Park" -> mem0 stores "User likes Linkin Park"
    """
    messages_formatted = [
        {        "role": "user",
            "content": "I really like Linkin Park."
        },
        {
            "role": "assistant",
            "content": "That is a good choice."
        },
        {
            "role": "user",
            "content": "I think so too."
        },
        {
            "role": "assistant",
            "content": "What is your favorite song by them?"
        },
    ]

    # Store the conversation - mem0 will extract important facts
    mem0.add(messages_formatted, user_id=user_name)

def get_memory_by_query():
    """
    STEP 2: Recall memories
    Later, when you need information about the user, search for it
    Example: Query "What music does user like?" -> Returns "User likes Linkin Park"
    """
    mem0 = MemoryClient()
    # More specific query works better for semantic search
    query = f"What music does {user_name} like?"
    results = mem0.search(
        query, 
        user_id=user_name,
        filters={"user_id": user_name}  # Add explicit filters as required by API v2
    )

    # Handle response format - API v2 returns {"results": [...]}
    if isinstance(results, dict) and "results" in results:
        memories_list = results["results"]
    elif isinstance(results, list):
        memories_list = results
    else:
        memories_list = []

    memories = [
        {
            "memory": result["memory"],
            "updated_at": result["updated_at"]
        }
        for result in memories_list
    ]
    memories_str = json.dumps(memories)
    print(f"Memories: {memories_str}")
    return memories_str


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    
    # First, add the memory (run this once to store)
    print("=== Step 1: Adding memory ===")
    add_memory()
    print("\n")
    
    # Then, search for it later
    print("=== Step 2: Recalling memory ===")
    get_memory_by_query()
