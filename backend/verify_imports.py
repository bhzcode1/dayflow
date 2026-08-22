try:
    import fastapi
    from fastapi import APIRouter, Depends, HTTPException, status
    print("✓ fastapi and submodules imported successfully")
except ImportError as e:
    print("✗ fastapi import failed:", e)

try:
    import uvicorn
    print("✓ uvicorn imported successfully")
except ImportError as e:
    print("✗ uvicorn import failed:", e)

try:
    import sqlalchemy
    from sqlalchemy import create_engine, sessionmaker, declarative_base, Column, Integer, String
    print("✓ sqlalchemy and submodules imported successfully")
except ImportError as e:
    print("✗ sqlalchemy import failed:", e)

try:
    import pydantic
    from pydantic import BaseModel
    print("✓ pydantic and submodules imported successfully")
except ImportError as e:
    print("✗ pydantic import failed:", e)
