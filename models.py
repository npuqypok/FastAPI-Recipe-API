"""Database models module."""

from sqlalchemy import JSON, Column, Integer, String, Text

from database import Base


class Recipe(Base):
    """Recipe database model.

    Attributes:
        id: Unique recipe identifier
        title: Dish name
        cooking_time: Cooking time in minutes
        ingredients: List of ingredients in JSON format
        description: Recipe text description
        views: Recipe view count
    """

    __tablename__ = "recipes"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False, index=True)
    cooking_time = Column(Integer, nullable=False)
    ingredients = Column(JSON, nullable=False)
    description = Column(Text, nullable=False)
    views = Column(Integer, default=0)
