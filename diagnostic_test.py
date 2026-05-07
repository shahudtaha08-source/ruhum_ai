import json, sys, traceback
from brain import Brain
from memory import MemoryManager

def check_ollama_status():
    try:
        import requests
        r = requests.get('http://localhost:11434', timeout=5)
        return True, f"Ollama reachable, status code {r.status_code}"
    except Exception as e:
        return False, f"Ollama not reachable: {e}"

def test_phi3_model():
    try:
        import requests
        payload = {"model": "phi3:latest", "prompt": "Say hello", "stream": False}
        resp = requests.post('http://localhost:11434/api/generate', json=payload, timeout=30)
        resp.raise_for_status()
        data = resp.json()
        return True, data.get('response', '').strip()
    except Exception as e:
        return False, str(e)

def test_brain():
    brain = Brain()
    alive = brain.is_alive()
    response = brain.think('Hello, who are you?', '')
    return alive, response

def test_memory():
    mem = MemoryManager()
    mem.save_conversation('User test', 'Assistant reply')
    recent = mem.get_recent_conversations()
    recent_len = len(recent)
    # Test duplicate detection (not implemented yet, just placeholder)
    return recent_len

def run_all():
    results = {}
    results['ollama'] = check_ollama_status()
    results['phi3_model'] = test_phi3_model()
    results['brain'] = test_brain()
    results['memory'] = test_memory()
    print(json.dumps(results, indent=2))

if __name__ == '__main__':
    run_all()
