LLM_EXPORT = [
    {
        "type": "function",
        "name": "get_location",
        "description": "Gets the location of the user.",
    },
    {
        "type": "function",
        "name": "get_current_weather",
        "description": "Gets the current weather in the provided location.",
        "parameters": {
            "type": "object",
            "location": {
                "type": "string",
                "description": "The city and state, e.g. San Francisco, CA",
            },
            "format": {
                "type": "string",
                "enum": ["celsius", "fahrenheit"],
                "default": "celsius",
            },
            "required": ["location"],
        },
    },
]

WS_IMPORT = 'from test_tools import *'

def get_location():
    return {"location": "San Francisco"}

def get_current_weather(location, format="celsius"):
    return {"sunny": True, "temperature": 21, "format": format}
