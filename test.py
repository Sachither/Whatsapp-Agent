import requests

response = requests.post(
    "http://localhost:8000/debug",
    data={
        "From": "whatsapp:+2348083241722",
        "Body": "Hello"
    },
    headers={
        "Content-Type": "application/x-www-form-urlencoded"
    }
)

print(response.status_code)
print(response.text)
print(response.headers)
