from __future__ import annotations
import os
import sys
from fastapi import FastAPI
from dependencies.dependencies import init_db, init_data_access_layer
from routes.joining_routes import api_router
from fastapi.middleware.cors import CORSMiddleware

SCRIPT_PATH = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(1, SCRIPT_PATH)

app = FastAPI()
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def main():
    full_restart = False
    if len(sys.argv) > 1 and sys.argv[1] == "--dev":
        full_restart = True
    init_db(full_restart)
    init_data_access_layer()


main()
