import requests
import json

# URL for login
url = "http://localhost:8000/api/auth/login"

# Admin credentials
login_data = {
    "student_id": "admin",
    "name": "관리자"
}

try:
    # Make POST request to login
    response = requests.post(url, json=login_data)
    
    if response.status_code == 200:
        token_data = response.json()
        print(f"Successfully logged in as admin")
        print(f"Access token: {token_data.get('access_token')}")
        
        # Save token to file for use in other scripts
        with open("admin_token.txt", "w") as f:
            f.write(token_data.get('access_token', ''))
            
        print("Token saved to admin_token.txt")
    else:
        print(f"Error: {response.status_code}")
        print(response.text)
except Exception as e:
    print(f"Error: {e}") 