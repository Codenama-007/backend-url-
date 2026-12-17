"""A tiny CRUD API for items, built with FastAPI.

Storage is an in-memory dict: everything is lost when the process exits.
That is deliberate for now -- once we put this in Docker, the reset will
become a useful lesson about containers.
"""

import asyncio
import contextlib
import os

import httpx
from fastapi import FastAPI, HTTPException, Response, status

from schemas import Item, ItemCreate, ItemUpdate

# --------------------------------------------------------------------------
# Keep-alive self-ping
# --------------------------------------------------------------------------

# Ping our own /health endpoint every 5 minutes so the process stays busy.
PING_INTERVAL = 300  # seconds
SELF_URL = os.getenv("SELF_URL", "http://127.0.0.1:8000/health")


async def keep_alive() -> None:
    """Call SELF_URL every PING_INTERVAL seconds until cancelled."""
    async with httpx.AsyncClient() as client:
        while True:
            await asyncio.sleep(PING_INTERVAL)
            try:
                await client.get(SELF_URL, timeout=10)
            except Exception:
                # Never let one failed ping kill the loop.
                pass


@contextlib.asynccontextmanager
async def lifespan(app: FastAPI):
    task = asyncio.create_task(keep_alive())
    try:
        yield
    finally:
        task.cancel()


app = FastAPI(title="Items API", version="0.1.0", lifespan=lifespan)


# --------------------------------------------------------------------------
# In-memory storage
# --------------------------------------------------------------------------

# dictionary that stores the list of Items and their Descriptions 
ITEMS: dict[int, Item] = {}
_next_id: int = 1


# --------------------------------------------------------------------------
# Endpoints
# --------------------------------------------------------------------------

# health check endpoint to check if the API is running
@app.get("/")
def root() -> dict[str, str]:
    """Health check, so the root URL is not a bare 404."""
    return {"status": "ok"}


@app.get("/health")
def health() -> dict[str, str]:
    """Health check used by the keep-alive self-ping."""
    return {"status": "ok"}



@app.get("/items", response_model = list[Item])
def list_items() -> list[Item]:
    """Return every item, in the order they were created."""
    print(ITEMS.values())
    return list(ITEMS.values())


@app.post("/items", response_model=Item, status_code=status.HTTP_201_CREATED)
def create_item(payload: ItemCreate) -> Item:
    """Create an item and assign it the next id."""
    
    # Made the _next_id variable global so that it can be accessed and modified within the function
    
    global _next_id
    
    # payload.model_dump() basically converts a Pydantic Object into python dictionary 
    # ** means unpacking the dictionary into keyword Arguments 
    item = Item(id=_next_id, **payload.model_dump())
    ITEMS[item.id] = item
    _next_id += 1
    return item


@app.get("/items/{item_id}", response_model=Item)
def get_item(item_id: int) -> Item:
    """Fetch a single item, or 404 if it does not exist."""
    item = ITEMS.get(item_id)
    if item is None:
        raise HTTPException(status_code=404, detail=f"Item {item_id} not found")
    return item


@app.patch("/items/{item_id}", response_model=Item)
def update_item(item_id: int, payload: ItemUpdate) -> Item:
    """Partially update an item: send only the fields you want to change."""
    item = ITEMS.get(item_id)
    if item is None:
        raise HTTPException(status_code=404, detail=f"Item {item_id} not found")

    #  exclude_unset=True means that only the fields that are set in the payload will be included in the changes dictionary. This is important because we want to allow partial updates, where the client can send only the fields they want to change. that is only accept those changes that user provided in the payload and ignore the rest of the fields that are not provided in the payload.
    changes = payload.model_dump(exclude_unset=True)
    if not changes:
        raise HTTPException(status_code=400, detail="No fields to update")

    updated = item.model_copy(update=changes)
    ITEMS[item_id] = updated
    return updated


@app.delete("/items/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_item(item_id: int) -> Response:
    """Delete an item. 404 if it never existed."""
    if item_id not in ITEMS:
        raise HTTPException(status_code=404, detail=f"Item {item_id} not found")
    del ITEMS[item_id]
    return Response(status_code=status.HTTP_204_NO_CONTENT)

# put vs patch
'''

'''
