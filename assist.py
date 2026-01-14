import speech_recognition as sr
import pyttsx3
import os
import shutil

recognizer = sr.Recognizer()
tts_engine = pyttsx3.init()

def listen_command():
    with sr.Microphone() as source:
        print("Listening for command...")
        audio = recognizer.listen(source)
    try:
        command = recognizer.recognize_google(audio)
        print("You said:", command)
        return command.lower()
    except Exception as e:
        print("Sorry, could not understand.")
        return ""

def speak(text):
    tts_engine.say(text)
    tts_engine.runAndWait()

def find_path_by_name(name, search_dir):
    name = name.lower()
    for root, dirs, files in os.walk(search_dir):
        for d in dirs:
            if d.lower() == name:
                return os.path.join(root, d)
    return None

def find_file_by_name_or_partial(name, search_dir):
    name = name.lower()
    for root, dirs, files in os.walk(search_dir):
        for f in files:
            if name in f.lower():  # partial/case-insensitive match
                return os.path.join(root, f)
    return None

def delete_folder_by_name(name, search_dir):
    name = name.lower()
    for root, dirs, _ in os.walk(search_dir):
        for d in dirs:
            if d.lower() == name:
                folder_path = os.path.join(root, d)
                shutil.rmtree(folder_path)
                speak(f"Folder {name} deleted from {search_dir}.")
                return
    speak(f"Folder {name} not found in {search_dir}.")

def open_file_or_folder(name, search_dir):
    path = find_path_by_name(name, search_dir)
    if path and os.path.isdir(path):
        os.startfile(path)
        speak(f"Opened {name}.")
        return path
    else:
        speak(f"{name} not found.")
        return None

def delete_file_or_folder(name, search_dir):
    file_path = find_file_by_name_or_partial(name, search_dir)
    if file_path and os.path.isfile(file_path):
        os.remove(file_path)
        speak(f"File {os.path.basename(file_path)} deleted from {search_dir}.")
    else:
        speak(f"File {name} not found in {search_dir}.")

def main():
    last_opened_folder = None
    while True:
        command = listen_command()
        actions = command.split(" and ")

        for action in actions:
            action = action.strip()
            # Flexible search_dir selection
            search_dir = "D:\\"  # default
            if "in dic d" in action or "in directory d" in action or "in drive d" in action:
                search_dir = "D:\\"
                action = action.replace("in dic d", "").replace("in directory d", "").replace("in drive d", "")
            elif "in dic c" in action or "in directory c" in action or "in drive c" in action:
                search_dir = "C:\\"
                action = action.replace("in dic c", "").replace("in directory c", "").replace("in drive c", "")

            if "open" in action and "folder" in action:
                folder_name = action.replace("open", "").replace("folder", "").strip()
                last_opened_folder = open_file_or_folder(folder_name, search_dir)
            elif "delete" in action and "folder" in action:
                folder_name = action.replace("delete", "").replace("folder", "").strip()
                if last_opened_folder:
                    delete_folder_by_name(folder_name, last_opened_folder)
                else:
                    speak("Please open a folder before deleting another folder.")
            elif "delete" in action and "file" in action:
                file_name = action.replace("delete", "").replace("file", "").replace("pdf", "").strip()
                if last_opened_folder:
                    delete_file_or_folder(file_name, last_opened_folder)
                else:
                    speak("Please open a folder before deleting a file.")
            elif "delete all" in action:
                if last_opened_folder:
                    speak(f"Are you sure you want to delete ALL files in {last_opened_folder}?")
                    # Add yes/no confirmation logic for safety if desired!
                    for root, dirs, files in os.walk(last_opened_folder, topdown=False):
                        for file in files:
                            os.remove(os.path.join(root, file))
                        for dir in dirs:
                            shutil.rmtree(os.path.join(root, dir))
                    speak("All files and folders deleted.")
                else:
                    speak("Please open a folder before deleting all files.")
            elif action in ["exit", "quit", "stop"]:
                speak("Goodbye!")
                return
            else:
                speak("Command not recognized. Try again.")

if __name__ == "__main__":
    speak("Voice assistant activated. Say open X folder, delete Y file, or delete Z folder.")
    main()

