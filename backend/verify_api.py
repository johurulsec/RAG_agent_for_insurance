from fastapi.testclient import TestClient
from app.main import app
import sys
import os

# Add current directory to path to ensure imports work
sys.path.append(os.getcwd())

import httpx

# client = TestClient(app)
client = httpx.Client(base_url="http://localhost:8000", timeout=30.0)

def test_api():
    print("Testing API...")
    
    # Test Root
    response = client.get("/")
    assert response.status_code == 200
    print(f"Root endpoint: {response.json()}")
    
    # Test Chat
    # We mock the agent invocation or just test if it runs without error
    # Since we don't want to consume tokens or wait too long, we might hit an error if keys are invalid
    # But we fixed the key issue.
    # However, the agent graph might need the key too.
    # Let's try a simple question.
    
    print("Testing Chat endpoint...")
    try:
        response = client.post("/chat", json={"question": "What is Term Life Insurance?"})
        if response.status_code == 200:
            print(f"Chat response: {response.json()}")
        else:
            print(f"Chat failed: {response.status_code} - {response.text}")
    except Exception as e:
        print(f"Chat exception: {e}")

    print("Testing Chat Stream endpoint...")
    try:
        with client.stream("POST", "/chat/stream", json={"question": "What is Term Life Insurance?"}) as response:
            if response.status_code == 200:
                print("Stream started...")
                for chunk in response.iter_text():
                    print(chunk, end="", flush=True)
                print("\nStream finished.")
            else:
                print(f"Stream failed: {response.status_code} - {response.text}")
    except Exception as e:
        print(f"Stream exception: {e}")

    print("Testing Greeting (Router check)...")
    try:
        response = client.post("/chat", json={"question": "Hello"})
        if response.status_code == 200:
            print(f"Greeting response: {response.json()}")
        else:
            print(f"Greeting failed: {response.status_code} - {response.text}")
    except Exception as e:
        print(f"Greeting exception: {e}")

if __name__ == "__main__":
    test_api()
