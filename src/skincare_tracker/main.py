from fastapi import FastAPI

from skincare_tracker.api.images import router as images_router


app = FastAPI(
    title="Skincare Tracker",
)

app.include_router(images_router)