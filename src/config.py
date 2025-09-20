from pydantic_settings import BaseSettings, SettingsConfigDict
import os

class Settings(BaseSettings):
    DB_HOST: str
    DB_PORT: int
    DB_USER: str
    DB_PASS: str
    DB_NAME: str

    @property
    def database_url_asyncpg(self):
        return f"postgresql+asyncpg://{self.DB_USER}:{self.DB_PASS}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"

    @property
    def database_url_psycopg(self):
        return f"postgresql+psycopg://{self.DB_USER}:{self.DB_PASS}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"

    @staticmethod
    def get_path():
        path = str(os.path.abspath(__file__))
        src_path = os.path.join("src", "config.py")
        # print(path)
        # print(src_path)
        # print("вот", path[:-len(str(src_path))] + ".env")
        path = path[:-len(str(src_path))] + ".env" if path.endswith(src_path) else path
        print(path)
        return path

    model_config = SettingsConfigDict(env_file=get_path())

settings = Settings()