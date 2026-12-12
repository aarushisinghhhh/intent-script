
from fastapi import FastAPI

app = FastAPI(title="IntentScript")


@app.get("/")
def home():
    return {
        "message": "IntentScript Compiler is running"
    }