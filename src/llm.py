import requests
import datetime
import json

PROMPT_SYSTEM_DEVELOPER_TEMPLATE = """<|start|>system<|message|>You are ChatGPT, a large language model trained by OpenAI.
Knowledge cutoff: 2024-06
Current date and time: {current_date_and_time}

Reasoning: {reasoning_effort}

# Valid channels: analysis, commentary, final. Channel must be included for every message.
Calls to these tools must go to the commentary channel: 'functions'.<|end|>
<|start|>developer<|message|># Instructions

{system_prompt}

# Tools

## functions

namespace functions {{

{tools}

}} // namespace functions<|end|>
"""

class LLM:

    def __init__(self, llm_server='http://127.0.0.1:8080', debug=False):
        self.url = f'{llm_server}/completion'
        self.debug = debug
    
    def completion(self, prompt, max_tokens=1024, temperature=0.8):

        payload = {
            'prompt': prompt,
            'n_predict': max_tokens,
            'temperature': temperature,
            'stop': [
                '<|end|>',
                '<|return|>',
                '<|call|>'
            ],
            'stream': self.debug
        }

        if self.debug:

            print('> prompt >>>>>>>>>>>>>>>>>>>>>>')
            print( prompt )
            print('>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>')
            print('< completion <<<<<<<<<<<<<<<<<<')
            
            with requests.post(self.url, json=payload, stream=True) as response:
        
                response.raise_for_status()
                ln_data = len("data:")
                chunks = []

                for line in response.iter_lines():
                    if line:
                        decoded_line = line.decode('utf-8')
                        if decoded_line.startswith("data:"):
                            json_chunk = decoded_line[ ln_data : ].strip()
                            data = json.loads(json_chunk)
                            content = data.get('content', '')
                            if content:
                                print(content, end='', flush=True)
                                chunks.append( content )
                            if data.get('stop'):
                                break

                completion = ''.join( chunks )

            print('\n<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<')

        else:
    
            response = requests.post(self.url, json=payload)
            completion = response.json()['content'].strip()

        return completion
    
    def _render_system_developer(self, reasoning_effort, system_prompt, tools):
        return PROMPT_SYSTEM_DEVELOPER_TEMPLATE.format(
            current_date_and_time=datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S (%A)'),
            reasoning_effort=reasoning_effort,
            system_prompt=system_prompt,
            tools='\n\n'.join(map(self._render_tool, tools))
        )
    
    def _render_tool(self, tool):

        tool_description = '// {description}\ntype {name} = ('.format( **tool )

        if 'parameters' in tool:

            tool_description+= '_: {\n'

            for name, value in tool['parameters'].items():

                if name in ('type', 'required'):
                    continue

                if 'description' in value:
                    tool_description+= '// {description}\n'.format( **value )
                
                if name in tool['parameters']['required']:
                    tool_description+= f'{name}: '
                else:
                    tool_description+= f'{name}?: '

                if 'enum' in value:
                    tool_description+= '"' + '" | "'.join( value['enum'] ) + '",'
                else:
                    tool_description+= '{type},'.format( **value )

                if 'default' in value:
                    tool_description+= ' // default: {default}'.format( **value )

                tool_description+= '\n'

            tool_description+= '}'

        tool_description+= ') => any;'

        return tool_description

    def _render_message(self, message):

        harmony = '<|start|>{role}'.format( **message )

        if 'channel' in message:
            harmony+= '<|channel|>{channel}'.format( **message )
        
        if 'constrain' in message:
            harmony+= '<|constrain|>{constrain}'.format( **message )

        harmony+= '<|message|>{content}<|end|>'.format( **message )

        return harmony
    
    def chat_completion(self, messages, tools=list(), reasoning_effort='low', max_tokens=1024, temperature=0.8):
 
        if messages[0]['role'] == 'system':
            system_prompt = messages[0]['content']
            chat_index_start = 1
        else:
            system_prompt = 'You are a helpful assistant.'
            chat_index_start = 0

        prompt = self._render_system_developer(
            reasoning_effort,
            system_prompt,
            tools
        )
        prompt+= '\n'.join( map(self._render_message, messages[ chat_index_start : ]) )
        prompt+= '\n<|start|>assistant<|channel|>'

        completion = self.completion(prompt, max_tokens, temperature)

        message = {
            'role': 'assistant'
        }

        if '<|constrain|>json' in completion:
            completion = completion.replace('<|constrain|>json', '')
            message['constrain'] = 'json'

        channel, content = completion.split('<|message|>')
        message['channel'] = channel
        message['content'] = content

        return message