import requests
import json

def test_api():
    url = "http://localhost:8000/api/v1/localization/countries/"
    try:
        response = requests.get(url)
        print(f"Status Code: {response.status_code}")
        data = response.json()
        if isinstance(data, list):
            print(f"Total countries received: {len(data)}")
            print("Response is a raw list.")
        elif isinstance(data, dict):
            if 'results' in data:
                print(f"Total countries in results: {len(data['results'])}")
                print(f"Total count field: {data.get('count')}")
            else:
                print("Response is a dict but no 'results' key.")
                print(f"Keys: {list(data.keys())}")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_api()
