"""
Run the web application.

Usage:
    python run.py
"""

import uvicorn

if __name__ == "__main__":
    print("\nStarting server...")
    print("Open: http://localhost:8000\n")
    
    uvicorn.run(
        "api.main:app",
        host="127.0.0.1",
        port=8000,
        reload=True
    )
