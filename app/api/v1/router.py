from fastapi import APIRouter

from app.api.v1 import assets, issuers, holders, activity, stats, auth

router = APIRouter()

router.include_router(auth.router)
router.include_router(assets.router)
router.include_router(issuers.router)
router.include_router(holders.router)
router.include_router(activity.router)
router.include_router(stats.router)
