from src.services.db_init import init_users
import os

if __name__ == "__main__":
    init_users()
    path = "s/s/s/s/s/.env/src"
    print(path.find(".env/src"))
    path = str(os.path.abspath(__file__))
    path = path[:-9] if path.endswith("config.py") else path
    print(__name__)
    print(path)
