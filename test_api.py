import requests
import time

# Step 1 - submit research task
print('Submitting research task...')
response = requests.post('http://127.0.0.1:8000/research', 
    json={'query': 'what is quantum computing?'})
data = response.json()
print(f"Task ID: {data['task_id']}")
print(f"Status: {data['status']}")

# Step 2 - poll for result
task_id = data['task_id']
print('\nPolling for result...')
for i in range(10):
    time.sleep(3)
    result = requests.get(f"http://127.0.0.1:8000/result/{task_id}")
    result_data = result.json()
    print(f"Attempt {i+1}: {result_data['status']}")
    
    if result_data['status'] == 'completed':
        print(f"\nFinal Result:")
        print(result_data['result']['result'])
        break