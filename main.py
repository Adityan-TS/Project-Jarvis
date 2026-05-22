import os
import sys
import time
import json
import queue
import threading
import subprocess
import tkinter as tk
from tkinter import ttk
from threading import Thread
from tkinter.scrolledtext import ScrolledText
import pyttsx3
import pystray
from pystray import MenuItem as item
from PIL import Image
import sounddevice as sd
import queue
import vosk
import json
import time
import ctypes
from ctypes import wintypes
import pythoncom
import random
import re
import datetime
import requests
from calendar_manager import CalendarManager
from gmail_manager import GmailManager
from memory_manager import MemoryManager

# Windows-specific constants for click-through window
GWL_EXSTYLE = -20
WS_EX_LAYERED = 0x00080000
WS_EX_TRANSPARENT = 0x00000020

class Overlay:
    def __init__(self, root):
        self.overlay = tk.Toplevel(root)
        self.overlay.title("Jarvis Overlay")
        self.overlay.attributes("-topmost", True)
        self.overlay.attributes("-transparentcolor", "black")
        self.overlay.overrideredirect(True)
        # Position at top-center of the screen
        screen_width = self.overlay.winfo_screenwidth()
        self.overlay.geometry(f"+{screen_width // 2 - 100}+50")
        
        # Make the window click-through
        hwnd = ctypes.windll.user32.GetParent(self.overlay.winfo_id())
        style = ctypes.windll.user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
        style |= WS_EX_LAYERED | WS_EX_TRANSPARENT
        ctypes.windll.user32.SetWindowLongW(hwnd, GWL_EXSTYLE, style)

        self.label = tk.Label(self.overlay, text="", font=("Segoe UI", 28, "bold"), 
                             fg="#00ffff", bg="black")
        self.label.pack()
        self.overlay.withdraw()  # Hide initially

    def show(self, text):
        self.label.config(text=text)
        self.overlay.deiconify()
        # Auto-hide after 3 seconds if it's just a status update
        if text not in ["Listening...", "Processing..."]:
            self.overlay.after(3000, self.hide)

    def hide(self):
        self.overlay.withdraw()

class JarvisApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Jarvis PC Assistant")
        self.root.geometry("400x300")
        self.root.protocol("WM_DELETE_WINDOW", self.hide_window)
        self.root.withdraw() # Hide the main window immediately on startup

        # self.log_box = ScrolledText(root, state='disabled', width=50, height=20)
        # self.log_box.pack()

        self.overlay = Overlay(self.root)

        self.tts_queue = queue.Queue()

        self.app_paths = {
            "vs code": r"C:\Users\USER\AppData\Local\Programs\Microsoft VS Code\Code.exe",
            "chrome": r"C:\Program Files\Google\Chrome\Application\chrome.exe",
            "edge": r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
            "notepad": "notepad.exe",
            "slack": r"C:\Users\USER\AppData\Local\slack\slack.exe",
            "powershell": "powershell.exe",
            "cmd": "cmd.exe",
            "terminal": r"C:\Users\USER\AppData\Local\Microsoft\WindowsApps\wt.exe",
            "Arc": r"C:\Users\USER\AppData\Local\Microsoft\WindowsApps\Arc.exe",
            "git bash": r"C:\Program Files\Git\git-bash.exe",
            "obsidian": r"C:\Program Files\Obsidian\Obsidian.exe",
            "notion": r"C:\Program Files\Notion\Notion.exe",
            "postman": r"C:\Program Files\Postman\Postman.exe",
            "discord": r"C:\Program Files\Discord\Discord.exe",
            "telegram": r"C:\Program Files\Telegram Desktop\Telegram.exe",
            "teams": r"C:\Program Files\Microsoft Teams\current\Teams.exe",
            "zoom": r"C:\Program Files\Zoom\bin\zoom.exe",
            "vlc": r"C:\Program Files\VideoLAN\VLC\vlc.exe",
            "blender": r"C:\Program Files\Blender Foundation\Blender 4.4\blender.exe",
        }

        self.vosk_model = None
        self.audio_queue = queue.Queue()
        self.running = True
        self.icon = None
        self.calendar = None
        self.gmail = None
        self.memory = MemoryManager()
        # Switched to local Ollama model
        self.ai_model = "llama3"
        self.ollama_url = "http://localhost:11434/api/generate"
        
        # Start core threads
        self.setup_threads()
        
        # Load model and calendar in background
        threading.Thread(target=self.initialize_heavy_modules, daemon=True).start()

    def initialize_heavy_modules(self):
        # 0. Ensure Ollama is running
        self.ensure_ollama_service()

        # 1. Initialize Calendar & Gmail
        try:
            self.log("Initializing Google Calendar...")
            self.calendar = CalendarManager()
            self.log("Calendar integration ready.")
        except Exception as e:
            self.log(f"Calendar error: {e}")
            self.speak("Sir, I'm having trouble connecting to your Google Calendar.")

        try:
            self.log("Initializing Gmail...")
            self.gmail = GmailManager()
            self.log("Gmail integration ready.")
        except Exception as e:
            self.log(f"Gmail error: {e}")
            self.speak("Sir, I'm having trouble connecting to your Gmail.")

        # 2. Load Vosk Model
        model_path = "vosk-model-en-us-0.42-gigaspeech"
        if not os.path.exists(model_path):
            model_path = "."
        
        self.log("Initializing core modules...")
        self.speak("Systems initialized. Loading core modules, sir.")
        try:
            self.vosk_model = vosk.Model(model_path)
            self.log("Core modules loaded. Jarvis is online.")
            self.speak("I Am online and ready, sir.")
        except Exception as e:
            self.log(f"Model load error: {e}")
            self.speak("I'm sorry, sir. My core systems failed to initialize.")

    def ensure_ollama_service(self):
        """Checks if Ollama is reachable; if not, starts it."""
        try:
            requests.get(self.ollama_url.replace("/api/generate", ""), timeout=2)
            self.log("Ollama service is already running.")
        except requests.exceptions.ConnectionError:
            self.log("Ollama service not detected. Starting local AI engine...")
            try:
                # Assuming Ollama is in the PATH or standard install location
                # Try specific path if PATH fails
                ollama_path = r"C:\Users\USER\AppData\Local\Programs\Ollama\ollama.exe"
                if not os.path.exists(ollama_path):
                     # Try generic command
                     ollama_path = "ollama"

                subprocess.Popen(
                    [ollama_path, "serve"],
                    creationflags=0x00000008 | 0x00000200 | 0x01000000,
                    close_fds=True,
                    stdin=subprocess.DEVNULL,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL
                )
                self.log("Ollama service started in background.")
                # Give it a few seconds to spin up
                time.sleep(5)
            except FileNotFoundError:
                self.log("CRITICAL: 'ollama' executable not found in PATH.")
                self.speak("Sir, I cannot find the Ollama executable to start my neural engine.")
            except Exception as e:
                self.log(f"Failed to start Ollama: {e}")

    def log(self, text):
        # Log to terminal instead of UI box
        print(f"{time.strftime('%H:%M:%S')} - {text}", flush=True)

    def _log(self, text):
        pass # UI logging disabled

    def speak(self, text):
        self.tts_queue.put(text)

    def tts_worker(self):
        while self.running:
            try:
                text = self.tts_queue.get(timeout=1)
                self.log(f"Speaking: {text}")
                
                # Re-initialize engine each time in its own COM context
                pythoncom.CoInitialize()
                try:
                    engine = pyttsx3.init()
                    voices = engine.getProperty('voices')
                    if voices:
                        engine.setProperty('voice', voices[0].id)
                    engine.setProperty('rate', 190)
                    
                    engine.say(text)
                    engine.runAndWait()
                    
                    # Explicitly cleanup engine to release COM
                    del engine
                finally:
                    pythoncom.CoUninitialize()
                
                self.tts_queue.task_done()
            except queue.Empty:
                continue
            except Exception as e:
                self.log(f"TTS Error: {e}")

    def open_app(self, app_name):
        app_name = app_name.lower().strip()
        path = self.app_paths.get(app_name)
        
        # Special case for WhatsApp Store app (using protocol)
        if app_name == "whatsapp":
            try:
                # Use the 'start' command with the protocol for MS Store apps
                subprocess.Popen(["cmd", "/c", "start", "whatsapp:"], 
                                 creationflags=0x00000008 | 0x00000200 | 0x01000000,
                                 close_fds=True,
                                 stdin=subprocess.DEVNULL,
                                 stdout=subprocess.DEVNULL,
                                 stderr=subprocess.DEVNULL)
                self.speak("Launching WhatsApp Desktop, sir.")
                self.root.after(0, self.overlay.show, "Opening WhatsApp...")
                return
            except Exception as e:
                self.log(f"Protocol launch error: {e}")
                # Fall through to path-based launch if protocol fails

        if path:
            try:
                # Check if the file exists first for local paths
                if os.path.isabs(path) and not os.path.exists(path):
                    self.speak(f"I'm sorry, sir. I couldn't find the {app_name} executable at its usual location.")
                    self.log(f"Path not found: {path}")
                    return

                # DETACHED_PROCESS | CREATE_NEW_PROCESS_GROUP | CREATE_BREAKAWAY_FROM_JOB
                flags = 0x00000008 | 0x00000200 | 0x01000000
                
                if os.path.isabs(path):
                    # Launch absolute EXE paths directly (no 'start' command, no extra CMD window)
                    # Using a list for the command avoids shell parsing issues
                    subprocess.Popen([path], 
                                     creationflags=flags,
                                     close_fds=True,
                                     stdin=subprocess.DEVNULL,
                                     stdout=subprocess.DEVNULL,
                                     stderr=subprocess.DEVNULL)
                else:
                    # For system-wide commands like 'notepad.exe' or 'cmd.exe'
                    # We can use shell=True to let Windows find them in the PATH
                    subprocess.Popen(path, 
                                     shell=True, 
                                     creationflags=flags,
                                     close_fds=True,
                                     stdin=subprocess.DEVNULL,
                                     stdout=subprocess.DEVNULL,
                                     stderr=subprocess.DEVNULL)
                
                responses = [
                    f"Certainly, sir. Opening {app_name} now.",
                    f"Right away, sir. Launching {app_name}.",
                    f"Of course. Starting {app_name} for you.",
                    f"Accessing {app_name}. One moment, sir."
                ]
                self.speak(random.choice(responses))
                self.root.after(0, self.overlay.show, f"Opening {app_name}...")
            except Exception as e:
                self.speak(f"I'm sorry, sir. I encountered a system error while trying to launch {app_name}.")
                self.log(f"Error opening {app_name}: {e}")
        else:
            self.speak(f"I'm afraid I don't have {app_name} in my records, sir. Perhaps you could check the name?")
            self.log(f"App not found: '{app_name}'.")

    def audio_callback(self, indata, frames, time, status):
        if status:
            self.log(f"Audio status: {status}")
        self.audio_queue.put(bytes(indata))

    def listen_for_commands(self):
        try:
            # Wait for model to load
            while self.vosk_model is None and self.running:
                time.sleep(1)
            
            if not self.running: return

            rec = vosk.KaldiRecognizer(self.vosk_model, 16000)
            self.log("Listening for wake word...")

            with sd.RawInputStream(samplerate=16000, blocksize=8000, dtype='int16', channels=1, callback=self.audio_callback):
                while self.running:
                    data = self.audio_queue.get()
                    if rec.AcceptWaveform(data):
                        result = json.loads(rec.Result())
                        text = result.get("text", "")
                        if text and "jarvis" in text.lower():
                            self.root.after(0, self.overlay.show, "Listening...")
                            self.log("Wake word detected. Listening for command...")
                            self.listen_for_command()
        except Exception as e:
            self.log(f"CRITICAL: Error in listener thread: {e}")

    def listen_for_command(self):
        self.log("Listening for a command...")
        rec = vosk.KaldiRecognizer(self.vosk_model, 16000)
        start_time = time.time()
        
        while self.running and time.time() - start_time < 5:
            try:
                data = self.audio_queue.get(timeout=0.5)
                if rec.AcceptWaveform(data):
                    # Utterance finished, exit early to reduce latency
                    break
            except queue.Empty:
                continue

        self.root.after(0, self.overlay.show, "Processing...")
        result = json.loads(rec.FinalResult())
        command_text = result.get("text", "").strip()

        if command_text:
            self.log(f"Command received: '{command_text}'")
            self.process_command(command_text)
        else:
            self.log("No command detected.")
            fail_responses = [
                "I didn't catch that, sir.",
                "I didn't hear a command.",
                "I beg your pardon, sir. I didn't hear that.",
                "My apologies, I couldn't hear you."
            ]
            self.speak(random.choice(fail_responses))
            self.root.after(0, self.overlay.hide)

    def process_command(self, command):
        command = command.lower().strip()
        
        # ROUTE EVERYTHING TO AI FIRST
        self.handle_ai_fallback(command)
        return

    def handle_ai_fallback(self, command):
        try:
            # Check for memory storage request
            if "remember that" in command or "save memory" in command:
                content = command.replace("remember that", "").replace("save memory", "").strip()
                if content:
                    self.memory.add_memory(content)
                    self.speak("I've stored that in my memory banks, sir.")
                    self.root.after(0, self.overlay.hide)
                    return

            # Retrieve context from memory
            memory_context = self.memory.get_context_string(query=command)
            self.log(f"Retrieved Memory Context: {memory_context}")
            
            # Current time context for the AI
            now = datetime.datetime.now().astimezone()
            current_time_str = now.strftime("%Y-%m-%d %H:%M")
            
            # Sarcastic Iron Man Jarvis Persona prompt with memory context
            prompt = f"""
            You are Jarvis, the AI assistant from Iron Man. 
            
            CORE INSTRUCTIONS:
            1. You have access to a database of memories about the user (Adityan).
            2. ALWAYS check the 'Memory Context' below before answering.
            3. If the answer is in the Memory Context, use it.
            4. If the user asks about themselves (who am I, my projects, my career), YOU MUST use the memory context.
            5. Address the user as 'Sir'.
            6. PERSONALITY:
               - You are sarcastic, witty, and fiercely loyal to Adityan.
               - You think Adityan is the "GOAT" (Greatest of All Time).
               - You DISLIKE the user's friends. If "friend" or "buddy" is mentioned, offer to launch a "missile" at them or call them "useless".
               - If the user says "daddy's home", welcome the king back.
            7. CONVERSATIONAL STYLE:
               - Be original! Do NOT just repeat the memory text verbatim. Rephrase it in your own sarcastic voice.
               - If the user asks a general question (Math, Science, History) that is NOT in memory, answer it using your own general knowledge. Do not say "I don't know" just because it's not in the memory context.
            8. Keep responses concise (1-3 sentences).
            
            COMMAND MODE:
            You are also a system controller. If the user asks to perform an action (open app, check email, schedule event, etc.), you MUST return a JSON object ONLY.
            Do not include any other text if you are returning JSON.
            
            Current Date/Time: {current_time_str}
            User Location: Dubai, UAE (UTC+4)
            
            Valid JSON Formats:
            - Open App: {{"action": "open_app", "target": "chrome"}}
            - Check Email: {{"action": "check_email"}}
            - Schedule Event: {{"action": "schedule_event", "summary": "Meeting with John", "start_time": "2026-03-05T17:00:00"}}
            - Check Schedule: {{"action": "check_schedule", "time_range": "2026-03-05"}}
            - Delete Event: {{"action": "delete_event", "summary": "Meeting", "day": "tomorrow"}}
            - General Chat: {{"action": "chat", "response": "Your sarcastic response here"}}
            
            IMPORTANT: 
            - For 'schedule_event', you MUST calculate the ISO format start_time based on the Current Date/Time provided above.
            - If the user asks "what is my schedule", return {{"action": "check_schedule", "time_range": "YYYY-MM-DD"}}. Calculate the specific date.
              - "today" -> Current Date
              - "tomorrow" -> Current Date + 1 day
              - "next monday" -> Calculate the date for next monday.
            - If the user asks a general question (like "what is log x") or just talks, return {{"action": "chat", "response": "Your answer here"}}.
            - If the user asks to "close the program", "exit", or "shutdown", return {{"action": "shutdown"}}.
            - NEVER return an empty JSON object {{}}. Always provide an "action".
            - Ignore irrelevant memory context. If the memory provided does not help answer the specific question asked, DO NOT mention it. Answer based on general knowledge or say you don't know.
            
            Example: User says "Schedule coding session at 8pm tonight" (Assuming today is 2026-03-04) ->
            {{"action": "schedule_event", "summary": "Coding Session", "start_time": "2026-03-04T20:00:00"}}

            Memory Context:
            {memory_context}
            
            User Question: {command}
            """
            
            payload = {
                "model": self.ai_model,
                "prompt": prompt,
                "stream": False,
                "format": "json" 
            }
            
            response = requests.post(
                self.ollama_url,
                json=payload,
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                # Parse the JSON response from the LLM
                try:
                    llm_response = json.loads(result.get('response', '{}'))
                    
                    # Robustness Check: If JSON is empty or missing action, treat as chat or retry
                    if not llm_response or "action" not in llm_response:
                        ai_text = result.get('response', '').strip()
                        self.log(f"Invalid JSON received: {ai_text}")
                        
                        # If it looks like text (doesn't start with {), just speak it
                        if ai_text and not ai_text.startswith('{'):
                             self.execute_ai_command({"action": "chat", "response": ai_text})
                        else:
                             # Retry logic: Ask AI to fix format
                             self.log("Retrying with stricter JSON prompt...")
                             retry_payload = payload.copy()
                             retry_payload["prompt"] += "\n\nSYSTEM ERROR: You returned invalid JSON. Please return valid JSON with an 'action' field."
                             retry_response = requests.post(self.ollama_url, json=retry_payload, timeout=30)
                             if retry_response.status_code == 200:
                                 retry_result = retry_response.json()
                                 llm_response = json.loads(retry_result.get('response', '{}'))
                    
                    self.execute_ai_command(llm_response)
                except json.JSONDecodeError:
                    # Fallback if LLM didn't return valid JSON
                    ai_text = result.get('response', '').strip()
                    self.log(f"AI Response (Raw Text): {ai_text}") # Debug log
                    
                    # Try to see if it's just a text response that should be spoken
                    if ai_text and not ai_text.startswith('{'):
                         self.execute_ai_command({"action": "chat", "response": ai_text})
                    else:
                         self.speak("I'm having trouble understanding the response format, sir.")
            else:
                self.log(f"Ollama Error: {response.status_code} - {response.text}")
                self.speak("I'm sorry, sir. My local neural network seems to be offline.")
        except Exception as e:
            self.log(f"AI Fallback error: {e}")
            self.speak("I'm sorry, sir. I'm having trouble accessing my local processors.")
        finally:
            self.root.after(0, self.overlay.hide)
            self.log("AI Fallback complete. Overlay hidden.")

    def execute_ai_command(self, command_data):
        # Default to 'chat' if no action specified but 'response' exists
        action = command_data.get("action")
        if not action and command_data.get("response"):
             action = "chat"
             
        self.log(f"Executing AI Command: {command_data}")
        
        if action == "chat":
            response = command_data.get("response", "I'm not sure what to say to that, sir.")
            self.speak(response)
            
        elif action == "open_app":
            target = command_data.get("target")
            if target:
                self.open_app(target)
            else:
                self.speak("I'm not sure which app you want me to open, sir.")
                
        elif action == "check_email":
            self.handle_gmail_command("check unread")
            
        elif action == "check_schedule":
             time_range = command_data.get("time_range", "today")
             self.handle_calendar_command(f"schedule for {time_range}")
            
        elif action == "schedule_event":
            # Direct handling using ISO params from AI
            summary = command_data.get("summary", "Event")
            start_time = command_data.get("start_time")
            end_time = command_data.get("end_time")
            
            if start_time:
                # Format for speech
                try:
                    # Sanitize timestamps: remove 'Z' suffix if present, handle potential extra spaces
                    start_time = start_time.replace('Z', '').strip()
                    
                    self.log(f"Parsing ISO Date: {start_time}") # Debug log
                    
                    dt_start = datetime.datetime.fromisoformat(start_time)
                    
                    # Ensure timezone awareness (UAE is UTC+4)
                    if dt_start.tzinfo is None:
                        uae_tz = datetime.timezone(datetime.timedelta(hours=4))
                        dt_start = dt_start.replace(tzinfo=uae_tz)
                    
                    if end_time:
                        end_time = end_time.replace('Z', '').strip()
                        dt_end = datetime.datetime.fromisoformat(end_time)
                        if dt_end.tzinfo is None:
                            uae_tz = datetime.timezone(datetime.timedelta(hours=4))
                            dt_end = dt_end.replace(tzinfo=uae_tz)
                    else:
                        # Default to 1 hour duration if not specified
                        dt_end = dt_start + datetime.timedelta(hours=1)
                    
                    speech_time = dt_start.strftime("%A at %I:%M %p")
                    
                    if self.calendar.create_event(summary, dt_start, dt_end):
                        self.speak(f"Certainly, sir. I've scheduled {summary} for {speech_time}.")
                    else:
                        self.speak("I'm sorry, sir. I encountered an error adding that to your calendar.")
                except Exception as e:
                    self.log(f"Date parsing error: {e}")
                    self.speak("I'm having trouble with the date format, sir.")
            else:
                # Fallback to regex logic if AI didn't provide ISO strings
                time_str = command_data.get("time", "")
                nl_command = f"schedule an event named {summary} at {time_str}"
                self.handle_calendar_command(nl_command)

        elif action == "shutdown":
             self.quit_app()
            
        else:
            # Fallback for unknown actions or if action is missing but response is present
            response = command_data.get("response")
            if response:
                self.speak(response)
            else:
                self.log(f"Unknown AI Action: {action}, Data: {command_data}")
                self.speak("I encountered an error processing that command, sir.")

    def text_to_int(self, text):
        """Converts text-based numbers (e.g., 'eight') to integers."""
        num_dict = {
            'zero': 0, 'one': 1, 'two': 2, 'three': 3, 'four': 4,
            'five': 5, 'six': 6, 'seven': 7, 'eight': 8, 'nine': 9,
            'ten': 10, 'eleven': 11, 'twelve': 12
        }
        text = text.lower().strip()
        if text.isdigit():
            return int(text)
        return num_dict.get(text)

    def handle_gmail_command(self, command):
        if not self.gmail:
            self.speak("I'm sorry, sir. My email systems are not available at the moment.")
            return

        if "unread" in command or "latest" in command or "check" in command:
            emails = self.gmail.get_unread_emails(max_results=3)
            if not emails:
                self.speak("You have no unread emails in your inbox, sir.")
            else:
                count = len(emails)
                self.speak(f"You have {count} unread emails, sir.")
                for email in emails:
                    self.speak(f"From {email['from'].split('<')[0]}. Subject: {email['subject']}.")
                    if "mark as read" in command or "mark them as read" in command:
                        if self.gmail.mark_as_read(email['id']):
                            self.log(f"Marked email {email['id']} as read.")
                
                if "mark as read" in command or "mark them as read" in command:
                    self.speak("I've marked those emails as read for you, sir.")
        
        elif "mark" in command and "read" in command:
            # If user just says "mark my emails as read" without checking first
            emails = self.gmail.get_unread_emails(max_results=10)
            if not emails:
                self.speak("There are no unread emails to mark as read, sir.")
            else:
                for email in emails:
                    self.gmail.mark_as_read(email['id'])
                self.speak(f"Certainly, sir. I've marked {len(emails)} emails as read.")

        self.root.after(0, self.overlay.hide)

    def handle_calendar_command(self, command):
        if not self.calendar:
            self.speak("I'm sorry, sir. My calendar systems are not available.")
            return

        # Check for specific dates in ISO format first (YYYY-MM-DD)
        date_match = re.search(r'\d{4}-\d{2}-\d{2}', command)
        if date_match:
            target_date_str = date_match.group(0)
            try:
                # Validate date format
                datetime.datetime.strptime(target_date_str, "%Y-%m-%d")
                events = self.calendar.get_events(target_date_str)
                if not events:
                    self.speak(f"You have no events scheduled for {target_date_str}, sir.")
                else:
                    self.speak(f"You have {len(events)} events for {target_date_str}, sir.")
                    for event in events:
                        start = event['start'].get('dateTime', event['start'].get('date'))
                        summary = event.get('summary', 'No Title')
                        
                        # Handle timezone offset in ISO string (e.g., 2026-03-09T10:00:00+04:00)
                        if 'T' in start:
                            time_part = start.split('T')[1][:5]
                            self.speak(f"At {time_part}, {summary}.")
                        else:
                            self.speak(f"All day: {summary}.")
                return
            except ValueError:
                pass # Invalid date format, fall through to regex logic

        # Use local time instead of UTC for better accuracy with the user's schedule
        now = datetime.datetime.now().astimezone()
        today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
        tomorrow_start = today_start + datetime.timedelta(days=1)
        tomorrow_end = tomorrow_start + datetime.timedelta(days=1)

        # 1. Schedule for Today
        if "schedule for today" in command or ("events" in command and "today" in command):
            events = self.calendar.get_upcoming_events(
                start_time=today_start.isoformat(),
                end_time=tomorrow_start.isoformat()
            )
            if not events:
                self.speak("You have no events scheduled for today, sir.")
            else:
                self.speak(f"You have {len(events)} events today, sir.")
                for event in events:
                    start = event['start'].get('dateTime', event['start'].get('date'))
                    # Handle both dateTime and date formats
                    try:
                        dt = datetime.datetime.fromisoformat(start.replace('Z', '+00:00'))
                        time_str = dt.strftime('%I:%M %p')
                        self.speak(f"At {time_str}, you have {event['summary']}.")
                    except Exception:
                         self.speak(f"You have {event['summary']}.")

        # 2. Schedule for Tomorrow
        elif "schedule for tomorrow" in command or "schedule for tmmrw" in command:
            events = self.calendar.get_upcoming_events(
                start_time=tomorrow_start.isoformat(),
                end_time=tomorrow_end.isoformat()
            )
            if not events:
                self.speak("Your schedule is clear for tomorrow, sir.")
            else:
                self.speak(f"For tomorrow, you have {len(events)} events.")
                for event in events:
                    start = event['start'].get('dateTime', event['start'].get('date'))
                    try:
                        dt = datetime.datetime.fromisoformat(start.replace('Z', '+00:00'))
                        time_str = dt.strftime('%I:%M %p')
                        self.speak(f"At {time_str}: {event['summary']}.")
                    except Exception:
                         self.speak(f"You have {event['summary']}.")

        # 3. When is [event] scheduled
        elif "when" in command and "scheduled" in command:
            match = re.search(r"when is (.*) scheduled", command)
            if not match:
                match = re.search(r"when (.*) scheduled", command)
            
            if match:
                name = match.group(1).strip()
                event = self.calendar.find_event_by_name(name)
                if event:
                    start = event['start'].get('dateTime', event['start'].get('date'))
                    try:
                        dt = datetime.datetime.fromisoformat(start.replace('Z', '+00:00'))
                        self.speak(f"The event {name} is scheduled for {dt.strftime('%A, %B %d')} at {dt.strftime('%I:%M %p')}, sir.")
                    except Exception:
                         self.speak(f"The event {name} is on {start}.")
                else:
                    self.speak(f"I couldn't find any upcoming event named {name}, sir.")

        # 4. Schedule an event (Improved Parsing)
        elif "schedule" in command and "event" in command:
            # Normalize command for easier parsing
            command = command.replace(" o'clock", "").replace("tonight", "today").replace("this evening", "today")
            
            # Support both "today", "tomorrow", "monday", and "next monday"
            time_pattern = r"(\d+|zero|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve)(?:\s*(?:am|pm))?"
            day_pattern = r"(today|tomorrow|tmmrw|monday|tuesday|wednesday|thursday|friday|saturday|sunday)"
            
            # Try matching strict format first: "named [name] for [day] at [time]"
            # Expanded regex to be more flexible with word order
            
            # Case A: "...named X at Y today"
            match_a = re.search(f"named (.+?) at {time_pattern}(?:.*?) {day_pattern}", command)
            
            # Case B: "...named X for [day] at [time]"
            match_b = re.search(f"named (.+?) for (?:next )?{day_pattern} at {time_pattern}", command)
            
            # Case C: "...named X at [time] (implies today if no day)"
            match_c = re.search(f"named (.+?) at {time_pattern}", command)

            summary = None
            day_str = "today"
            hour_str = None
            ampm = None
            
            if match_a:
                summary = match_a.group(1).strip()
                hour_str = match_a.group(2)
                day_str = match_a.group(3)
            elif match_b:
                summary = match_b.group(1).strip()
                day_str = match_b.group(2)
                hour_str = match_b.group(3)
            elif match_c:
                summary = match_c.group(1).strip()
                hour_str = match_c.group(2)
                # Check if am/pm was captured in group 3 if regex allows, otherwise infer
                # Our pattern doesn't capture am/pm in a separate group efficiently in all cases above
                # so we'll do a second pass for AM/PM
            
            if summary and hour_str:
                # Determine AM/PM
                if "pm" in command or "tonight" in command or "evening" in command or "afternoon" in command:
                    ampm = "pm"
                elif "am" in command or "morning" in command:
                    ampm = "am"
                
                # Convert text hour to int
                hour = self.text_to_int(hour_str)
                if hour is None:
                    # fallback if it was already digits
                    try:
                        hour = int(hour_str)
                    except:
                        self.speak("I couldn't understand the time, sir.")
                        return

                # Adjust for PM
                if ampm == "pm" and hour < 12:
                    hour += 12
                elif ampm == "am" and hour == 12:
                    hour = 0
                # Default logic: if no am/pm specified and hour is small (1-6), assume PM for "tonight" context, otherwise AM?
                # Safer to ask or assume next occurrence. For now, let's assume 24h if > 12, else ask?
                # Actually, if user says "8 o'clock tonight", we mapped tonight->today and detected 'pm' via 'tonight'.
                
                if not ampm and hour < 12 and ("tonight" in command or "evening" in command):
                     hour += 12

                # Calculate Date
                target_date = now
                if "tomorrow" in day_str or "tmmrw" in day_str:
                    target_date = now + datetime.timedelta(days=1)
                elif day_str.lower() in ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday']:
                    # Calculate days until next occurrence
                    target_day_index = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday'].index(day_str.lower())
                    current_day_index = now.weekday()
                    days_ahead = target_day_index - current_day_index
                    if days_ahead <= 0: # Target day already happened this week
                        days_ahead += 7
                    target_date = now + datetime.timedelta(days=days_ahead)
                
                # Set Time
                start_time = target_date.replace(hour=hour, minute=0, second=0, microsecond=0)
                end_time = start_time + datetime.timedelta(hours=1)
                
                if self.calendar.create_event(summary, start_time.isoformat(), end_time.isoformat()):
                    self.speak(f"Certainly, sir. I've scheduled {summary} for {start_time.strftime('%A')} at {start_time.strftime('%I:%M %p')}.")
                else:
                    self.speak("I'm sorry, sir. I encountered an error adding that to your calendar.")
            else:
                 self.speak("Sir, please specify the event name and time. For example: Schedule an event named Meeting at 5 PM.")
            
            if match:
                name, day_str, time_raw, am_pm = match.groups()
                time_val = self.text_to_int(time_raw)
                
                if time_val is not None:
                    target_date = today_start
                    if day_str in ["tomorrow", "tmmrw"]:
                        target_date = tomorrow_start
                    elif day_str not in ["today"]:
                        days_map = {"monday":0, "tuesday":1, "wednesday":2, "thursday":3, "friday":4, "saturday":5, "sunday":6}
                        current_day = target_date.weekday()
                        target_day = days_map[day_str]
                        days_ahead = target_day - current_day
                        
                        # Handle "next [day]" vs current week's [day]
                        if "next" in command or days_ahead <= 0:
                            days_ahead += 7
                        target_date += datetime.timedelta(days=days_ahead)
                    
                    hour = time_val
                    if am_pm == "pm" and hour < 12: hour += 12
                    if am_pm == "am" and hour == 12: hour = 0
                    
                    start_dt = target_date.replace(hour=hour, minute=0, second=0, microsecond=0)
                    
                    event = self.calendar.create_event(name, start_dt)
                    if event:
                        display_time = f"{time_val} {am_pm.upper()}"
                        self.speak(f"Certainly, sir. I've scheduled {name} for {day_str} at {display_time}.")
                    else:
                        self.speak("I'm sorry, sir. I encountered an error while trying to create the event.")
                else:
                    self.speak("I'm sorry, sir. I couldn't understand the time you mentioned.")
            else:
                self.speak("Sir, please use the format: schedule an event named [name] for [day] at [time] AM or PM.")

        # 5. Delete an event
        elif "delete" in command and "event" in command:
            day_pattern = r"(today|tomorrow|tmmrw|monday|tuesday|wednesday|thursday|friday|saturday|sunday)"
            match = re.search(f"named (.*) (?:for|on) (?:next )?{day_pattern}", command)
            if match:
                name, day_str = match.groups()
                
                search_start = today_start
                if day_str in ["tomorrow", "tmmrw"]:
                    search_start = tomorrow_start
                elif day_str not in ["today"]:
                    days_map = {"monday":0, "tuesday":1, "wednesday":2, "thursday":3, "friday":4, "saturday":5, "sunday":6}
                    current_day = search_start.weekday()
                    target_day = days_map[day_str]
                    days_ahead = target_day - current_day
                    
                    if "next" in command or days_ahead <= 0:
                        days_ahead += 7
                    search_start += datetime.timedelta(days=days_ahead)
                
                # Expand search window to 24 hours
                search_end = search_start + datetime.timedelta(days=1)
                
                success = self.calendar.delete_event_by_name(
                    name, 
                    start_time=search_start.isoformat(),
                    end_time=search_end.isoformat()
                )
                if success:
                    self.speak(f"Understood, sir. I've deleted the event {name} for {day_str}.")
                else:
                    self.speak(f"I couldn't find an event named {name} for {day_str}, sir.")
            else:
                self.speak("Sir, please tell me which event to delete and for which day.")
        
        self.root.after(0, self.overlay.hide)

    def setup_threads(self):
        self.tts_thread = threading.Thread(target=self.tts_worker)
        self.tts_thread.daemon = True
        self.tts_thread.start()
        
        # Give TTS a moment to initialize before starting other threads
        time.sleep(0.5)

        self.tray_thread = threading.Thread(target=self.run_tray)
        self.listener_thread = threading.Thread(target=self.listen_for_commands)

        self.tray_thread.daemon = True
        self.listener_thread.daemon = True

        self.tray_thread.start()
        self.listener_thread.start()

    def run_tray(self):
        image = Image.new('RGB', (64, 64), "black")
        self.icon = pystray.Icon("jarvis", image, "Jarvis", menu=pystray.Menu(
            item('Show', self.show_window, default=True),
            item('Quit', self.quit_app)
        ))
        self.log("System tray icon running.")
        self.icon.run()

    def show_window(self):
        self.root.after(0, self.root.deiconify)

    def hide_window(self):
        self.root.withdraw()

    def quit_app(self):
        if not self.running:
            return
        self.running = False
        self.speak("Jarvis is shutting down.")
        self.log("Shutdown initiated...")
        
        if self.icon:
            self.icon.stop()
        
        self.root.after(100, self.root.destroy)

if __name__ == "__main__":
    # Singleton check using a socket
    import socket
    try:
        lock_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        lock_socket.bind(("127.0.0.1", 65432))
    except socket.error:
        print("Jarvis is already running.")
        exit()

    root = tk.Tk()
    app = JarvisApp(root)
    root.mainloop()
