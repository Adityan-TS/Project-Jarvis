import json
import datetime
from memory_manager import MemoryManager

def import_memories():
    mm = MemoryManager()
    
    memories_to_add = [
        # Instructions
        {"content": "Track all of Adityan's LeetCode progress starting from high school senior year, Feb 2026, with goal of FAANG. Record all problem solutions, times taken, runtime and memory notes, optimizations, and insights shared so far. This includes problems: findMedianSortedArrays, Container With Most Water, Remove Duplicates from Sorted Array, Rotated Sorted Array Search, moveZeroes, findDuplicate (optimized with set), minOperations, pivotArray, numIdenticalPairs, and all discussion about speed, TLE, and optimization insights. Keep all these as part of long-term progress tracking.", "tags": ["instructions", "leetcode", "goals"]},
        
        # Identity
        {"content": "User's name is Adityan.", "tags": ["identity", "name"]},
        {"content": "Adityan has reached the National Finals for Robotics.", "tags": ["identity", "robotics", "achievements"]},
        {"content": "Adityan qualified for the F1 in Schools UAE National Finals twice.", "tags": ["identity", "f1 in schools", "achievements"]},
        {"content": "Adityan won the Gold Medal and became the CBSE UAE 2024 U17 Chess Champion, qualifying for Nationals held in Jalandhar to represent the UAE.", "tags": ["identity", "chess", "achievements"]},
        {"content": "Adityan achieved a 1600 FIDE Standard Rating and has an active rank of 4600 in India.", "tags": ["identity", "chess", "stats"]},
        {"content": "Adityan got accepted into the Beyond AI Research Program by Thinking Beyond.", "tags": ["identity", "ai", "research"]},
        {"content": "Adityan is currently a part of the Beyond AI Program and is doing research on AI as part of CCIR and Zeriux Labs projects.", "tags": ["identity", "ai", "research"]},
        {"content": "Adityan is the Chief Graphics Designer for Team Celox for F1 in Schools.", "tags": ["identity", "f1 in schools", "role"]},
        {"content": "Adityan has completed the Cambridge Centre for International Research and BeyondAI Program.", "tags": ["identity", "education", "research"]},
        {"content": "Adityan has been programming for over four years in Python and Flutter, with a strong focus on AI.", "tags": ["identity", "skills", "programming"]},
        
        # Career
        {"content": "Zeriux Labs is an AI company focused on helping humanity through the latest technologies.", "tags": ["career", "zeriux labs"]},
        {"content": "Adityan got accepted as an AI/ML Intern at Dyne Research, where they work on real-world problems that can be solved using AI.", "tags": ["career", "internship", "dyne research"]},
        {"content": "Adityan was the Project/Team Lead for their NYAS project, where they built and fine-tuned an AI model, working through the whole process and coordinating with their team.", "tags": ["career", "projects", "nyas"]},
        {"content": "Zeriux Labs is partnered with Interns4Good Organization and has a company size of 25+ interns, with the majority from the partnership with Interns4Good. Zeriux Labs is also partnered with Amazon for Startups.", "tags": ["career", "zeriux labs"]},
        {"content": "Zeriux Labs has 3 projects: ProAct+ (Anti Procrastination app), ProSync+, and FocusForge. Adityan is the Lead Developer of all of them, which reached the Semi-Finals in the App Olympics for the best youth category among 1000+ teams.", "tags": ["career", "projects", "zeriux labs"]},
        
        # Projects
        {"content": "Satellite Tracking and Animation Project: Working on a project involving satellite tracking and animation, using TLE data for satellite propagation and a neural network model for prediction.", "tags": ["projects", "satellite", "ai"]},
        {"content": "ProAct+: An anti-procrastination app developed by Zeriux Labs.", "tags": ["projects", "zeriux labs", "apps"]},
        {"content": "ZORS AI: Focuses on AI-driven satellite trajectory prediction and is also a stock prediction AI model developed by Zeriux Labs.", "tags": ["projects", "zeriux labs", "ai"]},
        {"content": "ProSync+: A desktop app that optimally schedules tasks based on due dates and required hours per week.", "tags": ["projects", "zeriux labs", "apps"]},
        {"content": "FocusForge: A Chrome extension that tracks browser usage, provides insights, includes a focus mode that blocks entertainment sites, and features Today, This Week, and Monthly tracking for usage data.", "tags": ["projects", "zeriux labs", "apps"]},
        {"content": "NYAS Deepfake Detection Project: Adityan is gathering data and feedback for a NYAS project on deepfake detection.", "tags": ["projects", "nyas", "ai"]},
        {"content": "BeyondAI Research – Satellite Trajectory Prediction: Adityan's BeyondAI research focuses on satellite trajectory prediction and collision avoidance for the BeyondAI Research Program.", "tags": ["projects", "research", "ai"]},
        {"content": "Self-Supervised Image Enhancement Project: Using a Raspberry Pi 5 with 8GB of RAM for their self-supervised image enhancement project.", "tags": ["projects", "hardware", "ai"]},
        {"content": "ViSense: Built at Zeriux Labs.", "tags": ["projects", "zeriux labs"]},
        {"content": "HybridEnhancementNet: Adityan's model class is called HybridEnhancementNet, which combines Zero-DCE and CIDNet-inspired architecture for image enhancement. The model has layers for feature extraction, concatenation, and final enhancement with a residual connection. Conducting an ablation study using the LOL dataset, evaluating with metrics such as SSIM and LPIPS, and training with SSIM loss.", "tags": ["projects", "ai", "research", "model"]},
        
        # Preferences
        {"content": "Strong long-term focus on FAANG-level preparation and optimization mindset in coding (emphasis on runtime, memory, avoiding TLE, and structured problem logging).", "tags": ["preferences", "coding", "goals"]}
    ]
    
    print(f"Importing {len(memories_to_add)} memories...")
    
    for item in memories_to_add:
        # Check if duplicate exists to avoid double entry
        existing = mm.search_memories(item['content'], limit=1)
        if not existing or existing[0]['content'] != item['content']:
            mm.add_memory(item['content'], tags=item['tags'])
            print(f"Added: {item['content'][:30]}...")
        else:
            print(f"Skipped duplicate: {item['content'][:30]}...")
            
    print("Import complete.")

if __name__ == "__main__":
    import_memories()
