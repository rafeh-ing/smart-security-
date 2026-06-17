from zapv2 import ZAPv2

apikey = "smart-security-key"

zap = ZAPv2(
    apikey=apikey,
    proxies={
        "http": "http://127.0.0.1:8080",
        "https": "http://127.0.0.1:8080"
    }
)

print("Connected to ZAP")
print("Version:", zap.core.version)
