from fastapi import Request, HTTPException, status
from typing import List


async def verify_user_is_owner(
    request: Request,
    marketplace_id: int,
    user_id: int,
) -> None:
    from repositories.membership_repository import MembershipRepository

    if not MembershipRepository.is_owner(marketplace_id, user_id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only marketplace owners can perform this action",
        )


async def verify_user_is_member(
    request: Request,
    marketplace_id: int,
    user_id: int,
) -> None:
    from repositories.membership_repository import MembershipRepository

    if not MembershipRepository.check_marketplace_member(marketplace_id, user_id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not a member of this marketplace",
        )


async def verify_user_not_banned(
    request: Request,
    marketplace_id: int,
    user_id: int,
) -> None:
    from repositories.membership_repository import MembershipRepository

    status_value = MembershipRepository.get_user_status(marketplace_id, user_id)
    if status_value == "banned":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You have been banned from this marketplace",
        )


async def verify_user_has_permission(
    request: Request,
    marketplace_id: int,
    user_id: int,
    required_role: str = "buyer",
) -> None:
    from repositories.membership_repository import MembershipRepository

    role = MembershipRepository.get_user_role(marketplace_id, user_id)

    if role is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not a member of this marketplace",
        )

    if MembershipRepository.get_user_status(marketplace_id, user_id) == "banned":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You have been banned from this marketplace",
        )

    if required_role == "owner" and role != "owner":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only marketplace owners can perform this action",
        )


def get_action_from_request(request: Request) -> str:
    if request.method == "GET":
        return "view"
    elif request.method == "POST":
        return "create"
    elif request.method in ["PUT", "PATCH"]:
        return "update"
    elif request.method == "DELETE":
        return "delete"
    return "unknown"
