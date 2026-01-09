from __future__ import annotations

import uvicorn

from app.utils.fastapi_app import app


if __name__ == "__main__":
    uvicorn.run("app.utils.fastapi_app:app", host="0.0.0.0", port=8000, reload=True)
