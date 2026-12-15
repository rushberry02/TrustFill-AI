"""Deployment/authentication wrapper. No frozen app/ files are modified."""
from fastapi import FastAPI
from fastapi.responses import JSONResponse
from app.main import app as private_api
from hosting.demo_service import router

api=FastAPI(title='TrustFill AI reviewer gateway',docs_url=None,redoc_url=None)
api.include_router(router)
api.mount('/private',private_api)

@api.get('/health')
def health():
    return {'status':'ok','service':'trustfill-reviewer-gateway'}

@api.exception_handler(KeyError)
async def missing(request,exc):
    return JSONResponse(status_code=404,content={'detail':'This item is not available in your demo session.'})

@api.exception_handler(ValueError)
async def invalid(request,exc):
    return JSONResponse(status_code=422,content={'detail':str(exc)})

@api.exception_handler(RuntimeError)
async def unavailable(request,exc):
    return JSONResponse(status_code=503,content={'detail':'Service temporarily unavailable. Saved examples remain available; try again later.'})
