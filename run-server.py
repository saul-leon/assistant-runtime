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

# Flask App
from flask import Flask, send_file, send_from_directory, request
import json

app = Flask(__name__)

@app.route('/')
def serve_index():
    return send_file('X:\\ChatGPT-OSS\\src\\webui.html', mimetype='text/html')

@app.route('/<path:filename>')
def serve_workspace_file(filename):
    return send_from_directory('X:\\ChatGPT-OSS\\ws', filename)

@app.route('/chat_completion', methods=['POST'])
def chat_completion():

    data = request.get_json(silent=True)
    messages = data.get('messages')

    final_response, messages_chain_of_toughts = session.chat_completion(messages)

    return json.dumps({
        'response': final_response,
        'chain_of_toughts': messages_chain_of_toughts
    })

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=9090, debug=False)
