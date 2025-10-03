from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.exc import SQLAlchemyError, IntegrityError, DataError
from pydantic import ValidationError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import text
from datetime import datetime, timezone

from models import ContactCreate
from session import get_async_session

app = FastAPI()

@app.post('/contact')
async def create_contact(
    contact_data: ContactCreate,  
    session: AsyncSession = Depends(get_async_session)
):
    now = datetime.now(timezone.utc).replace(tzinfo=None)

    query = text(
        """INSERT INTO contact_form (first_name, last_name, email, phone_number, message, created_at) 
           VALUES (:first_name, :last_name, :email, :phone_number, :message, :created_at)"""
    )

    try:
        await session.execute(
            query,
            {
                'first_name': contact_data.first_name,
                'last_name': contact_data.last_name,
                'email': contact_data.email,
                'phone_number': contact_data.phone_number,
                'message': contact_data.message,
                'created_at': now
            }
        )
        await session.commit()

        return {
            "message": "Contact submitted successfully",
            "data": contact_data.model_dump()
        }

    except IntegrityError as e:
        await session.rollback()
        # e.g., UNIQUE constraint failed, NOT NULL violation
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Data integrity error: {str(e.orig)}"
        )

    except DataError as e:
        await session.rollback()
        # e.g., value too long, invalid type for column
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid data format: {str(e.orig)}"
        )

    except SQLAlchemyError as e:
        await session.rollback()
        # This catches things like: table not found, column doesn't exist, etc.
        error_str = str(e).lower()
        if "column" in error_str and ("does not exist" in error_str or "unknown column" in error_str):
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Database schema error: a required column is missing in the 'contact_form' table."
            )
        elif "relation" in error_str and "does not exist" in error_str:
            # PostgreSQL: "relation 'contact_form' does not exist"
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Database table 'contact_form' does not exist."
            )
        else:
            # Other SQLAlchemy errors (connection, syntax, etc.)
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="A database error occurred while saving the contact."
            )

    except Exception as e:
        await session.rollback()
        # Catch-all for any other unexpected errors
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An unexpected error occurred."
        )


@app.get('/contact')
async def get_contact(session: AsyncSession = Depends(get_async_session)):

    query = text(
        """SELECT first_name, last_name, phone_number, message, email FROM contact_form"""
    )

    result = await session.execute(query)

    rows = result.mappings().all()

    return rows