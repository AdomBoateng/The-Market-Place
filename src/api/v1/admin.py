from fastapi import APIRouter, Depends, HTTPException, status, Request
import logging
from middleware.admin_auth import get_current_admin
from middleware.rate_limit import rate_limit_middleware
from schemas.admin import (
    AdminRegisterRequest,
    SuspendUserRequest,
    DeactivateMarketplaceRequest,
    AuditLogFilter,
)
from services.admin_service import (
    admin_register,
    get_all_admins,
    suspend_admin,
    get_all_users,
    get_user_by_id,
    suspend_user,
    get_all_marketplaces,
    get_marketplace_by_id,
    deactivate_marketplace,
    get_marketplace_members,
    get_audit_logs,
    get_dashboard_metrics,
)

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/admin", tags=["Admin"])


@router.get("/reports")
async def get_reports_endpoint(
    request: Request,
    current_admin: dict = Depends(get_current_admin),
):
    rate_limit_middleware(request, "get_reports")

    try:
        metrics = await get_dashboard_metrics()
        return metrics
    except Exception as e:
        logger.error(f"Failed to get reports: {str(e)}")
        raise

@router.get("/dashboard/metrics")
async def get_dashboard_metrics_endpoint(
    request: Request,
    current_admin: dict = Depends(get_current_admin),
):
    rate_limit_middleware(request, "get_dashboard_metrics")

    try:
        metrics = await get_dashboard_metrics()
        return metrics
    except Exception as e:
        logger.error(f"Failed to get dashboard metrics: {str(e)}")
        raise

@router.post("/register")
async def register(
    request: Request, admin_request: AdminRegisterRequest
):
    rate_limit_middleware(request, "admin_register")

    try:
        result = await admin_register(admin_request)
        logger.info(f"Admin registered: {admin_request.email}")
        return result
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"Admin registration failed: {str(e)}")
        raise

@router.get("/users")
async def list_users(
    request: Request,
    current_admin: dict = Depends(get_current_admin),
    limit: int = 10,
    offset: int = 0,
):
    rate_limit_middleware(request, "list_users")
 
    try:
        users = await get_all_users(limit=limit, offset=offset)
        return {"users": users, "total": len(users)}
    except Exception as e:
        logger.error(f"Failed to list users: {str(e)}")
        raise


@router.get("/users/{user_id}")
async def get_user(
    request: Request,
    user_id: int,
    current_admin: dict = Depends(get_current_admin),
):
    rate_limit_middleware(request, "get_user")

    try:
        user = await get_user_by_id(user_id)
        return user
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        logger.error(f"Failed to get user: {str(e)}")
        raise

@router.post("/users/{user_id}/suspend")
async def suspend_user_endpoint(
    request: Request,
    user_id: int,
    suspend_request: SuspendUserRequest,
    current_admin: dict = Depends(get_current_admin),
):
    rate_limit_middleware(request, "suspend_user")

    try:
        user = await suspend_user(user_id, suspend_request.suspend)
        return {"success": True, "user": user}
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        logger.error(f"Failed to suspend user: {str(e)}")
        raise

@router.get("/marketplaces")
async def list_marketplaces(
    request: Request,
    current_admin: dict = Depends(get_current_admin),
    limit: int = 10,
    offset: int = 0,
):
    rate_limit_middleware(request, "list_marketplaces")
 
    try:
        marketplaces = await get_all_marketplaces(limit=limit, offset=offset)
        return {"marketplaces": marketplaces, "total": len(marketplaces)}
    except Exception as e:
        logger.error(f"Failed to list marketplaces: {str(e)}")
        raise


@router.get("/marketplaces/{marketplace_id}")
async def get_marketplace(
    request: Request,
    marketplace_id: int,
    current_admin: dict = Depends(get_current_admin),
):
    rate_limit_middleware(request, "get_marketplace")

    try:
        marketplace = await get_marketplace_by_id(marketplace_id)
        return marketplace
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        logger.error(f"Failed to get marketplace: {str(e)}")
        raise

@router.post("/marketplaces/{marketplace_id}/deactivate")
async def deactivate_marketplace_endpoint(
    request: Request,
    marketplace_id: int,
    deactivate_request: DeactivateMarketplaceRequest,
    current_admin: dict = Depends(get_current_admin),
):
    rate_limit_middleware(request, "deactivate_marketplace")

    try:
        marketplace = await deactivate_marketplace(
            marketplace_id, deactivate_request.deactivate
        )
        return {"success": True, "marketplace": marketplace}
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        logger.error(f"Failed to deactivate marketplace: {str(e)}")
        raise

@router.get("/marketplaces/{marketplace_id}/members")
async def get_marketplace_members_endpoint(
    request: Request,
    marketplace_id: int,
    current_admin: dict = Depends(get_current_admin),
):
    rate_limit_middleware(request, "get_marketplace_members")

    try:
        members = await get_marketplace_members(marketplace_id)
        return {"marketplace_id": marketplace_id, "members": members}
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        logger.error(f"Failed to get marketplace members: {str(e)}")
        raise

@router.get("/audit-logs")
async def get_audit_logs_endpoint(
    request: Request,
    filter_params: AuditLogFilter = Depends(),
    current_admin: dict = Depends(get_current_admin),
):
    rate_limit_middleware(request, "get_audit_logs")

    try:
        result = await get_audit_logs(filter_params)
        return result
    except Exception as e:
        logger.error(f"Failed to get audit logs: {str(e)}")
        raise

@router.get("/admins")
async def list_admins(
    request: Request,
    current_admin: dict = Depends(get_current_admin),
    limit: int = 10,
    offset: int = 0,
):
    rate_limit_middleware(request, "list_admins")
 
    try:
        admins = await get_all_admins(limit=limit, offset=offset)
        return {"admins": admins, "total": len(admins)}
    except Exception as e:
        logger.error(f"Failed to list admins: {str(e)}")
        raise


@router.post("/admins/{admin_id}/suspend")
async def suspend_admin_endpoint(
    request: Request,
    admin_id: int,
    suspend_request: SuspendUserRequest,
    current_admin: dict = Depends(get_current_admin),
):
    rate_limit_middleware(request, "suspend_admin")

    try:
        admin = await suspend_admin(admin_id, suspend_request.suspend)
        return {"success": True, "admin": admin}
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        logger.error(f"Failed to suspend admin: {str(e)}")
        raise
