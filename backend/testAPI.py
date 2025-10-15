import requests

url = "http://127.0.0.1:8000/api/upload"
file_path = r"D:\Nikhil\BTECH\Projects\meeting-summarizer\sample_meeting.mp3"

with open(file_path, "rb") as f:
    files = {"file": f}
    response = requests.post(url, files=files)

print(response.status_code)
print(response.json())
