import requests

try:
    # 1. Get the JS file name from directory listing (simulated, since we know it)
    js_filename = "index-BcSS9Dg8.js"
    url = f"http://localhost:3000/assets/{js_filename}"
    
    print(f"Fetching {url}...")
    response = requests.get(url)
    
    print(f"Status Code: {response.status_code}")
    print("Headers:")
    for k, v in response.headers.items():
        print(f"  {k}: {v}")
        
    if response.status_code == 200:
        print(f"\nContent Context (first 100 bytes): {response.content[:100]}")
    else:
        print("Failed to fetch JS file.")
        
except Exception as e:
    print(f"Error: {e}")
