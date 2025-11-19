"""CRUD operations module."""

from typing import List, Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from models import Recipe
from schemas import RecipeCreate


class RecipeCRUD:
    """Class for recipe database operations."""

    @staticmethod
    async def get_all_recipes(db: AsyncSession) -> List[Recipe]:
        """Get all recipes sorted by views and cooking time.

        Args:
            db: Async database session

        Returns:
            List[Recipe]: List of recipes sorted by views (desc)
                and cooking_time (asc)
        """
        query = select(Recipe).order_by(Recipe.views.desc(), Recipe.cooking_time.asc())
        result = await db.execute(query)
        return list(result.scalars().all())

    @staticmethod
    async def get_recipe_by_id(db: AsyncSession, recipe_id: int) -> Optional[Recipe]:
        """Get recipe by ID and increment view counter.

        Args:
            db: Async database session
            recipe_id: Recipe ID

        Returns:
            Recipe: Found recipe or None
        """
        query = select(Recipe).where(Recipe.id == recipe_id)
        result = await db.execute(query)
        recipe = result.scalar_one_or_none()

        if recipe:
            recipe.views += 1
            await db.commit()
            await db.refresh(recipe)

        return recipe

    @staticmethod
    async def create_recipe(db: AsyncSession, recipe_data: RecipeCreate) -> Recipe:
        """Create new recipe.

        Args:
            db: Async database session
            recipe_data: Recipe creation data

        Returns:
            Recipe: Created recipe
        """
        recipe_dict = recipe_data.dict()
        db_recipe = Recipe(**recipe_dict)
        db.add(db_recipe)
        await db.commit()
        await db.refresh(db_recipe)
        return db_recipe
