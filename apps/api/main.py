from fastapi import FastAPI

app = FastAPI(title="LiveShop B2B API")


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}
