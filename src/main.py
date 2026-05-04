from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import JSONResponse

from src.api.v1.auth import router as auth_router
from src.api.v1.marketplace import router as marketplace_router
from src.api.v1.post import router as post_router
from src.api.v1.images import router as images_router
from src.api.v1.profiles import router as profiles_router
from src.api.v1.scheduler import router as scheduler_router
from src.api.v1.admin import router as admin_router
from src.config.settings import settings

app = FastAPI(
    title=settings.app_name,
    description="Quantum Marketplace API",
    version="1.0.0",
    debug=settings.debug,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    return {"message": "Quantum Marketplace API"}


@app.get("/health")
async def health_check():
    return {"status": "healthy"}


@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    return JSONResponse(status_code=500, content={"detail": "An error occurred"})


app.include_router(auth_router)
app.include_router(marketplace_router)
app.include_router(post_router)
app.include_router(images_router)
app.include_router(profiles_router)
app.include_router(scheduler_router)
app.include_router(admin_router)

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
