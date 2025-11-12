import requests  
import json  
url = "http://localhost:8000/api/assessment/questions"  
response = requests.get(url)  
print(response.json())  
