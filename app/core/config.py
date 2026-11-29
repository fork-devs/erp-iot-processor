from functools import lru_cache
from typing import List
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime configuration loaded from environment variables."""

    # Server settings
    ENVIRONMENT: str = Field(default="dev", description="Runtime environment (dev, staging, prod)")
    SERVER_PORT: int = Field(default=8088, description="HTTP server listening port")
    LOG_LEVEL: str = Field(default="INFO", description="Structured JSON logging level")

    # Kafka Consumer settings
    KAFKA_BROKERS: str = Field(default="localhost:9092", description="Comma-separated Kafka brokers")
    KAFKA_SECURITY_PROTOCOL: str = Field(default="PLAINTEXT", description="Kafka security protocol (PLAINTEXT, SSL, SASL_SSL)")
    KAFKA_SASL_MECHANISM: str = Field(default="SCRAM-SHA-256", description="Kafka SASL mechanism (PLAIN, SCRAM-SHA-256, SCRAM-SHA-512)")
    KAFKA_SASL_USERNAME: str = Field(default="", description="Kafka SASL username")
    KAFKA_SASL_PASSWORD: str = Field(default="", description="Kafka SASL password")
    KAFKA_CA_CERT_PEM: str = Field(default="", description="Optional PEM CA certificate for TLS")
    KAFKA_GROUP_ID: str = Field(default="erp-iot-processor-group", description="Consumer group ID")
    KAFKA_TELEMETRY_TOPIC: str = Field(default="telemetry.raw", description="Raw telemetry input topic")
    KAFKA_DLQ_TOPIC: str = Field(default="telemetry.dlq", description="Dead letter queue topic")
    KAFKA_ALERTS_TOPIC: str = Field(default="iot.alerts", description="Topic to publish diagnostic alerts for analytics")
    KAFKA_BATCH_SIZE: int = Field(default=100, description="Max batch size before processing flush")
    KAFKA_BATCH_TIMEOUT_MS: int = Field(default=500, description="Max batch wait timeout in milliseconds")
    KAFKA_AUTO_OFFSET_RESET: str = Field(default="latest", description="Offset reset policy (earliest, latest)")

    # TimescaleDB settings
    TIMESCALE_HOST: str = Field(default="localhost", description="TimescaleDB / PostgreSQL host")
    TIMESCALE_PORT: int = Field(default=5432, description="TimescaleDB / PostgreSQL port")
    TIMESCALE_DB: str = Field(default="erp_telemetry", description="Database name")
    TIMESCALE_USER: str = Field(default="postgres", description="Database user")
    TIMESCALE_PASSWORD: str = Field(default="postgres", description="Database password")
    TIMESCALE_SSL: str = Field(default="", description="Optional SSL mode (e.g. require)")
    TIMESCALE_DSN: str = Field(default="", description="Optional full database DSN override")
    TIMESCALE_POOL_MIN: int = Field(default=2, description="Minimum asyncpg connection pool size")
    TIMESCALE_POOL_MAX: int = Field(default=10, description="Maximum asyncpg connection pool size")

    # MongoDB settings
    MONGO_URI: str = Field(default="mongodb://localhost:27017", description="MongoDB connection string URI")
    MONGO_DB: str = Field(default="iot_diagnostics", description="MongoDB database name")

    FLEET_SERVICE_URL: str = Field(default="http://erp-fleet-service:8083", description="Fleet service base URL")

    # Security settings
    JWT_SECRET_KEY: str = Field(default="development-secret-key-32-bytes-min!!", description="JWT validation key")
    JWKS_URL: str = Field(
        default="http://erp-auth-service:8081/.well-known/jwks.json",
        description="JWKS URI for RS256 JWT verification",
    )
    JWT_ISSUER: str | None = Field(default=None, description="Optional expected JWT issuer")

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )

    @property
    def kafka_broker_list(self) -> List[str]:
        return [b.strip() for b in self.KAFKA_BROKERS.split(",") if b.strip()]

    def kafka_client_kwargs(self) -> dict:
        """Build TLS/SASL keyword arguments for aiokafka when SSL or SASL_SSL is enabled."""
        proto = self.KAFKA_SECURITY_PROTOCOL.strip().upper()
        if proto not in {"SSL", "SASL_SSL"}:
            return {}
        import ssl

        ca_pem = self.KAFKA_CA_CERT_PEM.replace("\\n", "\n").strip()
        ssl_ctx = ssl.create_default_context(cadata=ca_pem) if ca_pem else ssl.create_default_context()
        kwargs: dict = {"security_protocol": proto, "ssl_context": ssl_ctx}
        if proto == "SASL_SSL" and self.KAFKA_SASL_USERNAME:
            kwargs.update(
                {
                    "sasl_mechanism": self.KAFKA_SASL_MECHANISM.strip().upper(),
                    "sasl_plain_username": self.KAFKA_SASL_USERNAME,
                    "sasl_plain_password": self.KAFKA_SASL_PASSWORD,
                }
            )
        return kwargs

    @property
    def timescale_dsn(self) -> str:
        if self.TIMESCALE_DSN:
            return self.TIMESCALE_DSN
        base = f"postgresql://{self.TIMESCALE_USER}:{self.TIMESCALE_PASSWORD}@{self.TIMESCALE_HOST}:{self.TIMESCALE_PORT}/{self.TIMESCALE_DB}"
        if self.TIMESCALE_SSL:
            return f"{base}?sslmode={self.TIMESCALE_SSL}"
        return base


@lru_cache
def get_settings() -> Settings:
    """Return a cached singleton instance of Settings."""
    return Settings()
