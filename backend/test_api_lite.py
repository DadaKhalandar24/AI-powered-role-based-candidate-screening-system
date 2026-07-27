import os
from dotenv import load_dotenv
load_dotenv('.env')
from langchain_google_genai import ChatGoogleGenerativeAI
llm = ChatGoogleGenerativeAI(model='gemini-2.0-flash-lite', google_api_key=os.getenv('GEMINI_API_KEY'))
try:
    print(llm.invoke('hi').content)
except Exception as e:
    print(f'ERROR: {e}')
