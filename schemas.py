"""Pydantic request/response models for the Items API.

Kept out of main.py so the API surface -- what comes in from a client and what
goes back out -- can be read without scrolling past endpoint code. As more
routes appear, they import their models from here.

Three separate models on purpose:
  ItemCreate -> what a client sends on POST (no id: the server assigns it)
  ItemUpdate -> what a client sends on PUT (every field optional)
  Item       -> what we send back (id + fields)
"""

from pydantic import BaseModel, Field


class ItemCreate(BaseModel):
    name: str = Field(min_length=1, examples=["Keyboard"])
    description: str | None = Field(default=None, examples=["Mechanical, brown switches"])


# this means that the fields in this model are optional, and if they are not provided, they will be set to None. This is important because we want to allow partial updates, where the client can send only the fields they want to change.
class ItemUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1)
    description: str | None = None


# This class is inherited by the class ItemCreate, so that the id field is added to the model. This is used for the response model of the API endpoints.
class Item(ItemCreate):
    id: int
