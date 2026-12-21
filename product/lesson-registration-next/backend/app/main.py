from fastapi import FastAPI

app = FastAPI(title="Next environment probe")

@app.get("/health")
def health():
    return {"status": "bootstrap", "external": "disabled"}
