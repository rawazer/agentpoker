import requests

url = "https://agentpoker.fly.dev/message"
data = {
    "content": "ראווה -31\nכרמט +19\nשקנאי +12\n#table"
}

response = requests.post(url, json=data)
print(response.json())
