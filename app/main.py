from fastapi import FastAPI

app = FastAPI(title="hydro-service")


@app.get("/health/live")
def live():
    return {"status": "ok"}