import os
import time
import openai
import sys
from fastapi.testclient import TestClient
sys.path.insert(0, os.getcwd())
from app.main import app

client = TestClient(app)

print('health ->', client.get('/health').status_code)

# invalid ingest
r = client.post('/ingest', json={'file_path':'missing.pdf'})
print('/ingest missing ->', r.status_code, r.json())

# valid ingest
sample_file = os.path.join(os.getcwd(), 'sample_docs', 'business_plan.pdf')
r = client.post('/ingest', json={'file_path': sample_file})
print('/ingest sample ->', r.status_code)
job_id = r.json().get('job_id')
print('job_id', job_id)

# poll job status
status_url = f'/jobs/{job_id}'
for i in range(30):
    s = client.get(status_url)
    if s.status_code == 200:
        payload = s.json()
        print('status', payload)
        if payload.get('status') == 'completed':
            break
    else:
        print('status not found yet', s.status_code)
    time.sleep(1)

# patch openai to avoid external calls
class FakeChatCompletion:
    @staticmethod
    def create(model, messages, max_tokens=512):
        return {'choices':[{'message':{'content':'Target customers are small businesses and startups.'}}]}

openai.ChatCompletion = FakeChatCompletion

ask = client.post('/ask', json={'job_id': job_id, 'question':'Who are the target customers?'})
print('/ask ->', ask.status_code, ask.json())

print('verify done')
