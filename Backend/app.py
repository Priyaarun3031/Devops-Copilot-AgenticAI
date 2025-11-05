from fastapi import FastAPI

app = FastAPI(title='DevOps-Copilot Backend (dev stub)')

@app.get("/")
def root():
    return {"status": "ok", "note": "temporary dev entrypoint"}

# example health endpoint you can later wire to your real services
@app.get("/health")
def health():
    return {"status": "healthy"}
