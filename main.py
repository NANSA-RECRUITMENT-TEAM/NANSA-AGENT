from contextlib import asynccontextmanager
from fastapi import FastAPI
import httpx

CONSUL_URL = "http://localhost:8500"
SERVICE_ID = "nansa-agent-1"
SERVICE_NAME = "nansa-agent"
SERVICE_PORT = 8000


@asynccontextmanager
async def lifespan(app: FastAPI):
    await _register()
    yield
    await _deregister()


async def _register():
    async with httpx.AsyncClient() as client:
        await client.put(
            f"{CONSUL_URL}/v1/agent/service/register",
            json={
                "ID": SERVICE_ID,
                "Name": SERVICE_NAME,
                "Address": "127.0.0.1",
                "Port": SERVICE_PORT,
                "Check": {
                    "HTTP": f"http://127.0.0.1:{SERVICE_PORT}/health",
                    "Interval": "10s",
                    "Timeout": "5s",
                    "DeregisterCriticalServiceAfter": "30s",
                },
            },
        )
        print(f"[Consul] Registered '{SERVICE_NAME}'")


async def _deregister():
    async with httpx.AsyncClient() as client:
        await client.put(f"{CONSUL_URL}/v1/agent/service/deregister/{SERVICE_ID}")
        print(f"[Consul] Deregistered '{SERVICE_NAME}'")


app = FastAPI(title="nansa-agent", lifespan=lifespan)


@app.get("/health")
def health():
    return {"status": "UP", "service": "nansa-agent"}
