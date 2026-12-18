from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from app.database import Base, engine
import app.models  # noqa: F401
from app.routers import ads, ai, auth, health, meals, referrals, rewards, user
from app.serializers import iso_now
from seed import seed_database


@asynccontextmanager
async def lifespan(_app: FastAPI):
    try:
        Base.metadata.create_all(bind=engine, checkfirst=True)
        seed_database()
    except Exception as err:
        print("Database schema/seed init warning:", repr(err))
    yield


app = FastAPI(title="BiteWise API", version="1.0.0", lifespan=lifespan)

def _cors_headers(request: Request) -> dict[str, str]:
    origin = request.headers.get("origin")
    if not origin:
        return {}
    return {
        "Access-Control-Allow-Origin": origin,
        "Access-Control-Allow-Credentials": "true",
        "Vary": "Origin",
    }

app.add_middleware(
    CORSMiddleware,
    allow_origin_regex=r".*",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(HTTPException)
async def http_exception_handler(_request: Request, exc: HTTPException):
    if isinstance(exc.detail, dict):
        code = exc.detail.get("code", "HTTP_ERROR")
        message = exc.detail.get("message", "Request failed")
    else:
        code = "HTTP_ERROR"
        message = str(exc.detail)
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "success": False,
            "error": {"code": code, "message": message},
            "meta": {"timestamp": iso_now()},
        },
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(_request: Request, exc: RequestValidationError):
    errors = exc.errors()
    first_msg = errors[0].get("msg", "Invalid request payload format") if errors else "Invalid request payload format"
    return JSONResponse(
        status_code=400,
        content={
            "success": False,
            "error": {"code": "VALIDATION_ERROR", "message": first_msg},
            "meta": {"timestamp": iso_now()},
        },
    )


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    print("Unhandled server error:", repr(exc))
    return JSONResponse(
        status_code=500,
        headers=_cors_headers(request),
        content={
            "success": False,
            "error": {"code": "INTERNAL_ERROR", "message": "Internal Server Error"},
            "meta": {"timestamp": iso_now()},
        },
    )


app.include_router(health.router, prefix="/api/v1", tags=["Health"])
app.include_router(auth.router, prefix="/api/v1", tags=["Auth"])
app.include_router(user.router, prefix="/api/v1", tags=["User"])
app.include_router(meals.router, prefix="/api/v1", tags=["Meals"])
app.include_router(rewards.router, prefix="/api/v1", tags=["Rewards"])
app.include_router(referrals.router, prefix="/api/v1", tags=["Referrals"])
app.include_router(ads.router, prefix="/api/v1", tags=["Ads"])
app.include_router(ai.router, prefix="/api/v1", tags=["AI"])
