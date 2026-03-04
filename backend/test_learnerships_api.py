import requests
import json

def test_learnerships_api():
    url = "http://localhost:8000/api/v1/learnerships/programmes/"
    try:
        response = requests.get(url)
        print(f"Status Code: {response.status_code}")
        data = response.json()
        results = data.get('results', [])
        print(f"Total learnerships: {len(results)}")
        if results:
            first = results[0]
            print("First item keys:", list(first.keys()))
            print("First item role:", first.get('role'))
            print("First item cost_usd:", first.get('cost_usd'))
            # Check if role is populated for IDs 13-22
            roles = {item['id']: item.get('role') for item in results if item['id'] in range(13, 23)}
            print("Roles for IDs 13-22:", json.dumps(roles, indent=2))
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_learnerships_api()
