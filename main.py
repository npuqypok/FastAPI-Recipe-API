"""FastAPI main application module."""

from typing import List

from fastapi import Depends, FastAPI, HTTPException, Request, status
from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession

from crud import RecipeCRUD
from database import Base, engine, get_db
from schemas import RecipeCreate, RecipeDetail, RecipeSummary

app = FastAPI(
    title="Кулинарная книга API",
    description="""
API для управления рецептами кулинарной книги.

## Возможности:

* Получение списка рецептов - отсортированных по популярности
* Просмотр детальной информации о рецепте
* Создание новых рецептов

## Экраны приложения:

### Первый экран - список рецептов
Отображает таблицу со всеми рецептами, отсортированными по количеству просмотров.
Если количество просмотров совпадает, сортировка по времени приготовления.

Поля:
- Название блюда
- Количество просмотров
- Время приготовления (в минутах)

### Второй экран - детальная информация
Отображает полную информацию о рецепте:
- Название блюда
- Время приготовления
- Список ингредиентов
- Текстовое описание
    """,
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)


@app.on_event("startup")
async def startup():
    """Create tables on application startup."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


@app.get(
    "/",
    summary="Информация о API",
    description="Возвращает основную информацию о API кулинарной книги",
)
async def root():
    """Root API endpoint.

    Returns:
        dict: Service information
    """
    return {
        "message": "Добро пожаловать в API кулинарной книги!",
        "version": "1.0.0",
        "docs": "/docs",
        "endpoints": {
            "get_recipes": "GET /recipes",
            "get_recipe": "GET /recipes/{id}",
            "create_recipe": "POST /recipes",
        },
    }


@app.get(
    "/recipes",
    response_model=List[RecipeSummary],
    summary="Получить список всех рецептов",
    description="""
Возвращает список всех рецептов, отсортированных по популярности.

### Сортировка:
1. По количеству просмотров (убывание) - чем популярнее рецепт, тем выше
2. По времени приготовления (возрастание) - если просмотры совпадают

### Использование:
Первый экран приложения - таблица со списком рецептов

### Поля ответа:
- id: Уникальный идентификатор рецепта
- title: Название блюда
- cooking_time: Время приготовления в минутах
- views: Количество просмотров рецепта
    """,
)
async def get_all_recipes(db: AsyncSession = Depends(get_db)):
    """Get sorted list of all recipes.

    Args:
        db: Async database session

    Returns:
        List[RecipeSummary]: Recipe list for the first screen
    """
    return await RecipeCRUD.get_all_recipes(db)


@app.get(
    "/recipes/{recipe_id}",
    response_model=RecipeDetail,
    summary="Получить детальную информацию о рецепте",
    description="""
Возвращает полную информацию о конкретном рецепте по его ID.

### Особенности:
- При каждом успешном запросе счетчик просмотров увеличивается на 1
- Если рецепт не найден, возвращается ошибка 404

### Использование:
Второй экран приложения - детальная информация о рецепте

### Поля ответа:
- id: Уникальный идентификатор рецепта
- title: Название блюда
- cooking_time: Время приготовления в минутах
- ingredients: Список ингредиентов с количеством
- description: Подробное текстовое описание рецепта
- views: Количество просмотров (уже увеличенное на 1)
    """,
)
async def get_recipe(recipe_id: int, db: AsyncSession = Depends(get_db)):
    """Get detailed recipe information.

    Args:
        recipe_id: Recipe ID
        db: Async database session

    Returns:
        RecipeDetail: Detailed recipe information

    Raises:
        HTTPException: If recipe not found (404)
    """
    recipe = await RecipeCRUD.get_recipe_by_id(db, recipe_id)
    if recipe is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Рецепт с ID {recipe_id} не найден",
        )
    return recipe


@app.post(
    "/recipes",
    response_model=RecipeDetail,
    status_code=status.HTTP_201_CREATED,
    summary="Создать новый рецепт",
    description="""
Создает новый рецепт в кулинарной книге.

### Валидация:
- title: обязательное поле, максимум 200 символов
- cooking_time: обязательное поле, больше 0
- ingredients: минимум один ингредиент
- description: обязательное поле

### Особенности:
- Счетчик просмотров устанавливается в 0
- ID генерируется автоматически

### Пример тела запроса:
{
"title": "Борщ",
"cooking_time": 90,
"ingredients": [
{
"name": "Свекла",
"quantity": 2,
"unit": "шт"
},
{
"name": "Картофель",
"quantity": 3,
"unit": "шт"
}
],
"description": "Традиционный украинский суп..."
}    """,
)
async def create_recipe(recipe_data: RecipeCreate, db: AsyncSession = Depends(get_db)):
    """Create new recipe.

    Args:
        recipe_data: Recipe creation data
        db: Async database session

    Returns:
        RecipeDetail: Created recipe
    """
    return await RecipeCRUD.create_recipe(db, recipe_data)


@app.exception_handler(404)
async def not_found_exception_handler(request: Request, exc: Exception):
    """Handle 404 errors."""
    return JSONResponse(status_code=404, content={"detail": "Ресурс не найден"})


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
