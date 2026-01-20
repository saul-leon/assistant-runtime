# Prepare Workspace

from src.workspace import Workspace
from tools.loader import load_tools

tools, imports = load_tools('TEST', 'CODE', 'FILES', 'WEB')

workspace = Workspace(
    working_path='X:\\ChatGPT-OSS\\ws',
    tools_libs='X:\\ChatGPT-OSS\\tools',
    tools_imports=imports
)

# Setup Session
from src.session import Session

reasoning_effort = 'medium'

system_prompt = """You are a friendly assistant.
You have access to a *workspace* where you can read and/or write files.
Use markdown to display images files from *workspace*.
Each time you generate code, write it to a file in *workspace*, avoid to echo the content.
When instruction is not clear, ask for clarfications."""

max_tokens = 8 * 1024

session = Session(system_prompt, reasoning_effort, max_tokens, tools, workspace)

session.debug = True

# Command Line Session
from colorama import Fore
import json
import os

messages = []

def print_usage():
    os.system('cls' if os.name == 'nt' else 'clear')
    print('[New Chat] Commands: !q => exit, !r => new chat')

def save_chat():
    if messages:
        if input('\n\nDo you want to save this chat? [Y/N] ').lower() == 'y':
            with open(input('JSON Filename: '), 'w') as file:
                file.write( json.dumps(messages, indent=2) )

print_usage()

while True:

    print(Fore.GREEN) # User

    instruction = input('\n[User]\n')

    if instruction in ('!q', 'exit'):
        save_chat()
        break

    if instruction == '!r':
        save_chat()
        print_usage()
        instruction = input('\n[User]\n')
        messages = []

    messages.append({
        'role': 'user',
        'content': instruction
    })

    print(Fore.BLUE) # CoT if Any

    final_response, messages_chain_of_toughts = session.chat_completion(messages)

    messages.append(final_response)

    print(Fore.CYAN) # Response
    print('\n[Assistant]\n{content}'.format( **messages[-1] ))

