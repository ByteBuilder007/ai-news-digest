from fastapi import APIRouter

from backend.api.v1 import articles, auth, digests, sources, stats, users

api_router = APIRouter(prefix="/v1")

api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(articles.router, prefix="/articles", tags=["articles"])
api_router.include_router(digests.router, prefix="/digests", tags=["digests"])
api_router.include_router(sources.router, prefix="/sources", tags=["sources"])
api_router.include_router(stats.router, prefix="/stats", tags=["stats"])
api_router.include_router(users.router, prefix="/users", tags=["users"])
