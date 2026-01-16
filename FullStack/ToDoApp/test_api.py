import requests
import json

BASE_URL = "http://localhost:3000"

def test_api():
    # 1. Create a todo
    print("Testing POST /todos...")
    payload = {"title": "Test Todo", "completed": False}
    response = requests.post(f"{BASE_URL}/todos", json=payload)
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    todo_id = response.json()["id"]

    # 2. Get all todos
    print("\nTesting GET /todos...")
    response = requests.get(f"{BASE_URL}/todos")
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")

    # 3. Update the todo (Toggle completion)
    print(f"\nTesting PATCH /todos/{todo_id}...")
    payload = {"completed": True}
    response = requests.patch(f"{BASE_URL}/todos/{todo_id}", json=payload)
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")

    # 4. Delete the todo
    print(f"\nTesting DELETE /todos/{todo_id}...")
    response = requests.delete(f"{BASE_URL}/todos/{todo_id}")
    print(f"Status: {response.status_code}")

    # 4. Get all todos again (should be empty)
    print("\nTesting GET /todos again...")
    response = requests.get(f"{BASE_URL}/todos")
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")

if __name__ == "__main__":
    test_api()
