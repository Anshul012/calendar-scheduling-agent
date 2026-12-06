
from fastapi import APIRouter, HTTPException, status

from schemas.auth import UserRegister, UserLogin
from services.auth_service import register_user, login_user

router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)


@router.post("/register", status_code=status.HTTP_201_CREATED)
def register(request: UserRegister):

    try:
        user = register_user(request)

        return {
            "success": True,
            "message": "User registered successfully",
            "data": user
        }

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(e)
        )

    except Exception:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Something went wrong during registration"
        )



@router.post("/login")
def login(request: UserLogin):

    try:
        result = login_user(request)

        return {
            "success": True,
            "message": "Login successful",
            "data": result
        }

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e),
            headers={"WWW-Authenticate": "Bearer"}
        )

    except Exception:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Something went wrong during login"
        )
