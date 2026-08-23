try:
    import fastapi
    from fastapi import APIRouter, Depends, HTTPException, status
    print("[OK] fastapi and submodules imported successfully")
except ImportError as e:
    print("[FAIL] fastapi import failed:", e)

try:
    import uvicorn
    print("[OK] uvicorn imported successfully")
except ImportError as e:
    print("[FAIL] uvicorn import failed:", e)

try:
    import sqlalchemy
    from sqlalchemy import create_engine, Column, Integer, String
    from sqlalchemy.orm import sessionmaker, declarative_base
    print("[OK] sqlalchemy and submodules imported successfully")
except ImportError as e:
    print("[FAIL] sqlalchemy import failed:", e)

try:
    import pydantic
    from pydantic import BaseModel
    print("[OK] pydantic and submodules imported successfully")
except ImportError as e:
    print("[FAIL] pydantic import failed:", e)
