import requests

url = "http://127.0.0.1:8000/upload-resume"

# Setup the payload and files
data = {"user_id": "test-user-123"}
files = {"file": open("sample_resume.pdf", "rb")}

print("Sending request to:", url)
response = requests.post(url, data=data, files=files)

print("\nResponse Status Code:", response.status_code)
print("Response JSON:")
try:
    print(response.json())
except Exception as e:
    print(response.text)
