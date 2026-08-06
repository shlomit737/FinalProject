"""
Legacy launcher kept for compatibility.

Prefer: python main.py
"""

import uvicorn

if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
