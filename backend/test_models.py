import os, requests
from dotenv import load_dotenv
load_dotenv('.env')
res = requests.get(f'https://generativelanguage.googleapis.com/v1beta/models?key={os.getenv("GEMINI_API_KEY")}')
print([m['name'] for m in res.json().get('models', []) if 'generateContent' in m.get('supportedGenerationMethods', [])])
