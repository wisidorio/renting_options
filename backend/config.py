import os
import platform
from dotenv import load_dotenv


load_dotenv()


class Settings:
    MYSQL_USER: str = os.getenv("MYSQL_USER", "root")
    MYSQL_PASSWORD: str = os.getenv("MYSQL_PASSWORD", "root")
    MYSQL_HOST: str = os.getenv("MYSQL_HOST", "127.0.0.1")
    MYSQL_PORT: str = os.getenv("MYSQL_PORT", "3306")
    MYSQL_DB: str = os.getenv("MYSQL_DB", "busca_aluguel")

    # Optional direct override (e.g., for tests or SQLite):
    DATABASE_URL: str | None = os.getenv("DATABASE_URL")

    # Optional: prefer host.docker.internal when running inside WSL
    PREFER_DOCKER_HOST_INTERNAL: bool = os.getenv("PREFER_DOCKER_HOST_INTERNAL", "false").lower() == "true"

    LOCAL_DESEJADO_NOME: str = os.getenv("LOCAL_DESEJADO_NOME", "Myralys Pharma")
    LOCAL_DESEJADO_LAT: float = float(os.getenv("LOCAL_DESEJADO_LAT", "-23.583387389392286"))
    LOCAL_DESEJADO_LNG: float = float(os.getenv("LOCAL_DESEJADO_LNG", "-46.684118244028724"))

    @property
    def SQLALCHEMY_DATABASE_URI(self) -> str:
        if self.DATABASE_URL:
            return self.DATABASE_URL

        mysql_host = self.MYSQL_HOST

        # WSL-friendly fallback if desired
        if self.PREFER_DOCKER_HOST_INTERNAL:
            try:
                if "microsoft" in platform.uname().release.lower() and self.MYSQL_HOST in ("127.0.0.1", "localhost"):
                    mysql_host = "host.docker.internal"
            except Exception:
                pass

        return (
            f"mysql+pymysql://{self.MYSQL_USER}:{self.MYSQL_PASSWORD}"
            f"@{mysql_host}:{self.MYSQL_PORT}/{self.MYSQL_DB}?charset=utf8mb4"
        )


settings = Settings()
