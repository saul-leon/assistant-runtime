
LLM_EXPORT = [
    {
        "type": "function",
        "name": "view_webpage",
        "description": "Gets webpage content.",
        "parameters": {
            "type": "object",
            "url": {
                "type": "string",
                "description": "URL that will be view.",
            },
            "required": ["url"],
        },
    },
]

WS_IMPORT = 'from web_tools import *'

import requests
import markdownify
import bs4

def view_webpage(url):

    response = requests.get(url, headers={"User-Agent": "Mozilla/5.0"})
    response.raise_for_status()

    filename = url.replace('http://', '').replace('https://', '').replace('/', '.').strip('.') + '.md'
    soup = bs4.BeautifulSoup(response.text, "html.parser")
    content = markdownify.markdownify(str(soup.body or soup), heading_style="ATX")

    with open(filename, 'w', encoding='utf-8') as file:
        file.write( content )

    return {
        "url": url,
        "content_filename_on_workspace": filename,
        "content_markdown": content,
    }
