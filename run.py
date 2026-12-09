from pathlib import Path
import os
import uvicorn

if __name__ == "__main__":
    os.chdir(Path(__file__).resolve().parent)
    print("LeadFlow AI: http://127.0.0.1:8000")
    print("Press Ctrl+C to stop the server.")
    uvicorn.run("app:app", host="127.0.0.1", port=8000)
