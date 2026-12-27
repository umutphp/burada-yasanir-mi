from fastapi import FastAPI

app = FastAPI(title="Burada Yaşanır mı?")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
