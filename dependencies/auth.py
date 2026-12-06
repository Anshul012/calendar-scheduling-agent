
import jwt

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from database.database import get_db_connection
from utils.token import JWT_SECRET_KEY, JWT_ALGORITHM


# Extract JWT from Authorization header
bearer_scheme = HTTPBearer()


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme)
):
    token = credentials.credentials

    # Standard authentication error
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"}
    )

    try:
        # 1. Verify JWT signature and expiration
        payload = jwt.decode(
            token,
            JWT_SECRET_KEY,
            algorithms=[JWT_ALGORITHM]
        )

        # 2. Extract user ID
        user_id = payload.get("sub")

        if user_id is None:
            raise credentials_exception

        user_id = int(user_id)

    except (jwt.InvalidTokenError, ValueError, TypeError):
        raise credentials_exception

    # 3. Retrieve authenticated user from database
    connection = get_db_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                Idpk,
                Name,
                Email,
                IsActive
            FROM Users
            WHERE Idpk = ?
            AND IsActive = 1
        """, (user_id,))

        user = cursor.fetchone()

        if not user:
            raise credentials_exception

        # 4. Return authenticated user details
        return {
            "Idpk": user[0],
            "Name": user[1],
            "Email": user[2],
            "IsActive": user[3]
        }

    finally:
        connection.close()
