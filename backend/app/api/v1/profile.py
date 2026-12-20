from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.user import User, UserProfile
from app.schemas.user import UserMeResponse, UserProfileResponse, UserProfileUpdateRequest

router = APIRouter(prefix="/profile", tags=["User Profile"])


def _ensure_profile(user: User, db: Session) -> UserProfile:
    if user.profile is not None:
        return user.profile
    profile = UserProfile(user_id=user.id)
    db.add(profile)
    db.commit()
    db.refresh(profile)
    return profile


@router.get("", response_model=UserProfileResponse)
def get_profile(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> UserProfileResponse:
    profile = _ensure_profile(current_user, db)
    return UserProfileResponse.model_validate(profile)


@router.patch("", response_model=UserMeResponse)
def update_profile(
    payload: UserProfileUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> UserMeResponse:
    profile = _ensure_profile(current_user, db)
    updates = payload.model_dump(exclude_unset=True)

    if "full_name" in updates and updates["full_name"]:
        current_user.full_name = " ".join(updates.pop("full_name").strip().split())
    else:
        updates.pop("full_name", None)

    for field_name, field_value in updates.items():
        if field_name in {"target_roles", "target_locations"} and field_value is not None:
            cleaned_list = [item.strip() for item in field_value if item and item.strip()]
            setattr(profile, field_name, cleaned_list[:25])
        else:
            setattr(profile, field_name, field_value)

    db.commit()
    db.refresh(current_user)
    db.refresh(profile)

    return UserMeResponse(
        id=current_user.id,
        email=current_user.email,
        full_name=current_user.full_name,
        is_active=current_user.is_active,
        is_verified=current_user.is_verified,
        created_at=current_user.created_at,
        profile=UserProfileResponse.model_validate(profile),
    )
