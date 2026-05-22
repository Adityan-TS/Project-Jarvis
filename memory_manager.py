import json
import os
import datetime
from typing import List, Dict, Optional

class MemoryManager:
    def __init__(self, memory_file="jarvis_memory.json"):
        self.memory_file = memory_file
        self.memories: List[Dict] = []
        self.load_memories()

    def load_memories(self):
        """Loads memories from the JSON file."""
        if os.path.exists(self.memory_file):
            try:
                with open(self.memory_file, 'r', encoding='utf-8') as f:
                    self.memories = json.load(f)
            except json.JSONDecodeError:
                self.memories = []
        else:
            self.memories = []

    def save_memories(self):
        """Saves current memories to the JSON file."""
        with open(self.memory_file, 'w', encoding='utf-8') as f:
            json.dump(self.memories, f, indent=4)

    def add_memory(self, content: str, tags: List[str] = None):
        """Adds a new memory with a timestamp and optional tags."""
        memory = {
            "content": content,
            "timestamp": datetime.datetime.now().isoformat(),
            "tags": tags or []
        }
        self.memories.append(memory)
        self.save_memories()
        return memory

    def search_memories(self, query: str, limit: int = 10) -> List[Dict]:
        """Simple keyword search for memories."""
        query = query.lower()
        
        # Sort memories by newest first
        sorted_memories = sorted(self.memories, key=lambda x: x['timestamp'], reverse=True)
        
        # Split query into keywords for broader matching
        # Filter out common stop words to improve relevance
        stop_words = {'the', 'is', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by'}
        keywords = [w for w in query.split() if w not in stop_words]
        
        results = []
        for memory in sorted_memories:
            content = memory['content'].lower()
            tags = [t.lower() for t in memory.get('tags', [])]
            
            # If any keyword matches content or tags, include it
            if any(kw in content for kw in keywords) or any(any(kw in tag for tag in tags) for kw in keywords):
                results.append(memory)
                if len(results) >= limit:
                    break
        
        return results

    def get_recent_memories(self, limit: int = 5) -> List[Dict]:
        """Returns the most recent memories."""
        return sorted(self.memories, key=lambda x: x['timestamp'], reverse=True)[:limit]

    def get_context_string(self, query: str = None, limit: int = 5) -> str:
        """Returns a formatted string of relevant memories for the LLM context."""
        if query:
            relevant_memories = self.search_memories(query, limit)
        else:
            relevant_memories = self.get_recent_memories(limit)
            
        if not relevant_memories:
            return ""
            
        context_parts = ["Here is what I remember about this:"]
        for mem in relevant_memories:
            # Format: "- [Tag] Content (Date)"
            tags_str = f"[{', '.join(mem['tags'])}] " if mem['tags'] else ""
            date_str = datetime.datetime.fromisoformat(mem['timestamp']).strftime('%Y-%m-%d')
            context_parts.append(f"- {tags_str}{mem['content']} ({date_str})")
            
        return "\n".join(context_parts)
