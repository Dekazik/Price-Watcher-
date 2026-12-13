from fastapi.templating import Jinja2Templates

from src.database.db import get_products_count

templates = Jinja2Templates(directory="src/web/templates")
templates.env.globals["products_count"] = get_products_count
