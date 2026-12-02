from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

app = FastAPI()
app.mount("/static-frontend", StaticFiles(directory="frontend"), name="static-frontend")