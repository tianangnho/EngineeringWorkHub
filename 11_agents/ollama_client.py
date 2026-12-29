"""Local Ollama API adapter; Python standard library only."""
import json
import urllib.request
import urllib.error

def chat(base_url, model, system, user, timeout=120):
    if base_url.rstrip('/') not in ('http://127.0.0.1:11434', 'http://localhost:11434'):
        raise ValueError('Only local Ollama URLs are supported')
    payload={'model':model,'stream':False,'messages':[{'role':'system','content':system},{'role':'user','content':user}], 'options':{'temperature':0.2}}
    request=urllib.request.Request(base_url.rstrip('/')+'/api/chat',data=json.dumps(payload).encode('utf-8'),headers={'Content-Type':'application/json'},method='POST')
    try:
        with urllib.request.urlopen(request,timeout=timeout) as response:
            data=json.load(response)
    except (urllib.error.URLError,TimeoutError) as e:
        raise RuntimeError(f'Ollama unavailable: {e}. Check `ollama list` and the local Ollama service.') from e
    content=data.get('message',{}).get('content','')
    if not isinstance(content,str) or not content.strip():raise RuntimeError('Ollama returned no message content')
    return content.strip()
