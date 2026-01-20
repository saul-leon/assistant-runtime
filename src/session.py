import copy

from .llm import LLM
import json

class Session:

    def __init__(self, system_prompt='You are a friendly assistant.', reasoning_effort='low', max_tokens=8*1024, tools=[], workspace=None):

        self.system_prompt = system_prompt
        self.reasoning_effort = reasoning_effort
        self.max_tokens = max_tokens
        self.tools = tools
        self.workspace = workspace

        self.llm = LLM()
        #self.llm.debug = False

        self.debug = False

    def __del__(self):
        self.workspace.shutdown()

    def chat_completion(self, messages):

        if len(messages) == 0:
            raise Exception('Conversation is empty')

        messages_private = copy.deepcopy( messages )

        messages_private.insert(0, {
            "role": "system",
            "content": self.system_prompt
        })

        if self.debug:
            print('>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>')
        
        while True:

            response = self.llm.chat_completion(messages_private, self.tools, self.reasoning_effort, self.max_tokens)
            messages_private.append( response )

            if response['channel'] == 'final':
                break

            if 'constrain' in response:

                tool_name = response['channel'].split('to=functions.').pop().strip()
                
                if response['channel'] == '{}':
                    tool_call = f'{tool_name}()'
                else:
                    tool_call = f'{tool_name}(**{response["content"]})'

                tool_response = self.workspace.run_cell( tool_call )

                if self.debug:
                    print('\n[{role}][{channel}]\n{content}'.format( **messages_private[-1] ))

                messages_private.append({
                    'role': f'functions.{tool_name} to=assistant',
                    'channel': 'commentary',
                    'content': json.dumps( tool_response )
                })

            if self.debug:
                print('\n[{role}][{channel}]\n{content}'.format( **messages_private[-1] ))

        final_response = messages_private[ -1 ]
        del final_response['channel']

        if self.debug:
            print('<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<')

        return final_response, messages_private

