"""Pydantic schemas module."""

from typing import List

from pydantic import BaseModel, Field


class Ingredient(BaseModel):
    """Ingredient model.

    Attributes:
        name: Ingredient name
        quantity: Quantity
        unit: Unit of measurement
    """

    name: str = Field(..., example="Мука")
    quantity: float = Field(..., example=200)
    unit: str = Field(..., example="г")

    class Config:
        """Pydantic config."""

        schema_extra = {"example": {"name": "Мука", "quantity": 200, "unit": "г"}}


class RecipeBase(BaseModel):
    """Base recipe schema."""

    title: str = Field(..., max_length=200, example="Борщ")
    cooking_time: int = Field(..., gt=0, example=90)
    ingredients: List[Ingredient]
    description: str = Field(..., example="Традиционный украинский суп...")


class RecipeCreate(RecipeBase):
    """Schema for recipe creation."""

    pass


class RecipeSummary(BaseModel):
    """Schema for brief recipe display (recipe list).

    Used on the first screen of the application.
    """

    id: int
    title: str
    cooking_time: int
    views: int

    class Config:
        """Pydantic config."""

        orm_mode = True
        schema_extra = {
            "example": {"id": 1, "title": "Борщ", "cooking_time": 90, "views": 15}
        }


class RecipeDetail(RecipeBase):
    """Schema for detailed recipe display.

    Used on the second screen of the application.
    """

    id: int
    views: int

    class Config:
        """Pydantic config."""

        orm_mode = True
        schema_extra = {
            "example": {
                "id": 1,
                "title": "Борщ",
                "cooking_time": 90,
                "ingredients": [
                    {"name": "Свекла", "quantity": 2, "unit": "шт"},
                    {"name": "Картофель", "quantity": 3, "unit": "шт"},
                ],
                "description": "Традиционный украинский суп...",
                "views": 15,
            }
        }
