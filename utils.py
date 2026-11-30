import os
import io
import re
import logging
import json
from typing import Iterator, List, Callable, Any

import pypdf
import ollama
import requests
from bs4 import BeautifulSoup
from IPython.display import display, Markdown

logging.getLogger('pypdf').setLevel(logging.ERROR)

DEFAULT_SEARXNG_HOST = 'http://localhost:8080'
DEFAULT_OLLAMA_HOST = 'http://localhost:11434'
DEFAULT_OLLAMA_API_KEY = 'OLLAMA'

TOOL_ANSWER_TEMPLATE = (
'```python\n'
'{content}\n'
'```\n'
)

TEXT_ANSWER_TEMPLATE = """<details open>
<summary>
<u>{title}</u>
</summary>

<blockquote>

{text}

</blockquote>
</details>"""

def print_dictionary(d):
    j = json.dumps(d, indent=4)
    print(j)

def print_markdown(text: str):
    return display(Markdown(text), display_id=False)

def print_markdown_streaming(stream: Iterator[ollama.ChatResponse]):
    thinking_text = ''
    content_text = ''

    thinking_handle = None
    content_handle = None
    
    for chunk in stream:
        message = chunk['message']
        
        if 'thinking' in message:
            if not thinking_handle:
                thinking_handle = display(Markdown(thinking_text), display_id=True)

            thinking_text += message['thinking']
            answer_output = TEXT_ANSWER_TEMPLATE.format(title='Think', text=thinking_text)
            thinking_handle.update(Markdown(answer_output))
        elif 'content' in message:
            if not content_handle:
                content_handle = display(Markdown(content_text), display_id=True)

            content_text += message['content']
            answer_output = TEXT_ANSWER_TEMPLATE.format(title='Content', text=content_text)
            content_handle.update(Markdown(answer_output))

    answer = {
        'role': 'assistant',
        'content': content_text
    }

    if len(thinking_text) > 0:
        answer['thinking'] = thinking_text
        
    return answer

def send_message(client: ollama.Client, chat_model_name: str, user_message: str, past_messages: List[str] = [], think: bool = False, format: dict = None, options: dict = {}):
    past_messages.append({
        'role': 'user',
        'content': user_message
    })
    
    stream = client.chat(chat_model_name, past_messages, stream=True, think=think, format=format, options=options)
    assistant_message = print_markdown_streaming(stream)
    past_messages.append(assistant_message)

def tool_call(client: ollama.Client, chat_model_name: str, past_messages: List[str], tools: List[Callable], options: dict, think: bool = False):
    handle = None

    log = ''

    tool_dictionary = {
        tool.__name__: tool
        for tool in tools
    }
    
    response = client.chat(
        model=chat_model_name,
        messages=past_messages,
        tools=tools,
        think=think,
        options=options,
    )
    
    past_messages.append(response.message)
    tool_calls = response.message.tool_calls
    
    if tool_calls is None:
        return None
    
    for tool_call in tool_calls:
        tool_name = tool_call.function.name
        tool = tool_dictionary.get(tool_name) 
        
        if not tool:
            raise BaseException(f'Called an unknown tool: {tool_name}')

        if not handle:
            handle = display(Markdown(''), display_id=True)
    
        tool_arguments = tool_call.function.arguments
    
        args_str = ", ".join(f"{k}={v!r}" for k, v in tool_arguments.items())
        
        log += f"{tool_name}({args_str}) = "
        markdown_output = TOOL_ANSWER_TEMPLATE.format(content=log)
        handle.update(Markdown(markdown_output))
    
        result = tool(**tool_arguments)

        max_result_len = 100
        
        result_str = str(result)

        if len(result_str) > max_result_len:
            result_str = result_str[:max_result_len] + '...'

        log += result_str
        markdown_output = TOOL_ANSWER_TEMPLATE.format(content=log)
        handle.update(Markdown(markdown_output))
    
        past_messages.append({
            'role': 'tool',
            'tool_name': tool_name,
            'content': str(result)
        })

    return tool_name

def web_search(query: str):
    """
    Forwards the query to a web search engine and returns the matching results.  
    """
    searxng_host = os.environ.get('SEARXNG_HOST', DEFAULT_SEARXNG_HOST)
    response = requests.get(f'{searxng_host}/search', params={
        'q': query,
        'format': 'json',
    })
    
    response.raise_for_status()
    
    data = response.json()

    return [
        {
            'url': result['url'],
            'title': result['title'],
            'content': result['content']
        }
        for result in data['results']
    ]

def _is_pdf_response(url: str, response: requests.Response) -> bool:
    content_type = response.headers.get('Content-Type', '').lower()
    
    if 'application/pdf' in content_type or 'application/x-pdf' in content_type:
        return True
    
    if response.content.startswith(b'%PDF'):
        return True
    
    if url.lower().split('?')[0].endswith('.pdf'):
        return True
    
    return False

def _is_html_response(response: requests.Response) -> bool:
    html_sniff_re = re.compile(r"^\s*(?:<!doctype\s+html|<html[\s>])", re.IGNORECASE)

    content_type = response.headers.get("Content-Type", "").lower()
    mime_type = content_type.split(";", 1)[0].strip()

    if mime_type in ("text/html", "application/xhtml+xml"):
        return True

    snippet = response.content[:512].decode("utf-8", errors="ignore")
    if html_sniff_re.search(snippet):
        return True

    return False

def _parse_html_lines(text: str):
    soup = BeautifulSoup(text, 'html.parser')
    page = soup.body or soup

    for element in soup(['script', 'style', 'noscript']):
        element.decompose()

    lines = page.get_text().splitlines()
    lines = [line.strip() for line in lines if line.strip()]
    
    return lines

def _parse_pdf_lines(content: bytes) -> list[str]:
    reader = pypdf.PdfReader(io.BytesIO(content))
    lines: list[str] = []

    for page in reader.pages:
        page_text = page.extract_text() or ''
        lines.extend(line.strip() for line in page_text.splitlines() if line.strip())

    return lines

def web_fetch(url: str) -> dict[str, Any]:
    """
    Sends an HTTP request to the URL and returns its textual content. 
    """
    headers = {
        'User-Agent': 'MyCoolBot/1.0 (https://example.org/my-tool/; contact@example.org)',
        'Accept-Encoding': 'gzip',
    }

    try:
        response = requests.get(url, headers=headers, timeout=15)
    except requests.RequestException as e:
        return {
            'error': str(e),
        }

    status_code = response.status_code

    if not response.ok:
        return {
            'status_code': status_code,
            'error': response.reason,
        }

    if _is_pdf_response(url, response):
        lines = _parse_pdf_lines(response.content)
    elif _is_html_response(response):
        lines = _parse_html_lines(response.text)
    else:
        return {
            'status_code': status_code,
            'error': 'Unsupported content type.',
        }

    return {
        'status_code': status_code,
        'content': '\n'.join(lines),
    }

def ollama_connect_and_pull(model_name: str):
    host = os.environ.get('OLLAMA_HOST', DEFAULT_OLLAMA_HOST)
    auth = os.environ.get('OLLAMA_API_KEY', DEFAULT_OLLAMA_API_KEY)

    client = ollama.Client(host=host, headers={
        'Authorization': f'Bearer {auth}'
    })

    print(f'Pulling {model_name!r} onto {host!r}...')

    client.pull(model_name)

    return client
