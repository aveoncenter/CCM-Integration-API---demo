from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application configuration, loaded from environment / .env file."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    APP_NAME: str = "CCM Integration API"
    VERSION: str = "1.0.0"

    # ------------------------------------------------------------------
    # CCM SOAP Web Service credentials.
    # ------------------------------------------------------------------
    # While these are empty the CCMClient stays in MOCK mode and serves the
    # documentation examples. The moment all four are filled in .env, the
    # CCMClient switches to REAL SOAP mode automatically -- no code change.
    CCM_URL: str = ""          # e.g. http://81.192.7.150:8080/WsCcm/WebServiceCCM.asmx
    CCM_USERNAME: str = ""     # in_login  (20 alphanumeric chars, given by CCM)
    CCM_PASSWORD: str = ""     # in_password (20 alphanumeric chars, given by CCM)
    CCM_PRIVATE_KEY: str = ""  # 30-char private key used in the md5 control

    # ------------------------------------------------------------------
    # Screening-results push behaviour (SetSeancesResultats)
    # ------------------------------------------------------------------
    # The CCM spec requires results to be pushed every 30 minutes and whenever
    # a screening changes, with a MINIMUM of 30 minutes between connections.
    # Do not set this below 30 or CCM may reject the connection.
    CCM_PUSH_INTERVAL_MINUTES: int = 30

    # Turn the background scheduler on/off (useful in tests / local dev).
    CCM_SCHEDULER_ENABLED: bool = True

    # Where the pending-results queue is persisted so a restart does not lose
    # screenings that were accepted but not yet pushed to CCM.
    CCM_QUEUE_FILE: str = "pending_results.json"

    # Number of decimals used when the box-office takings (in_recette) are
    # serialised into the md5 control string. The one worked example in the
    # CCM documentation uses 2 decimals ("5456.23"). If CCM ever rejects the
    # control with error 1008 (IN_CONTROLE INCORRECT), this is the first knob
    # to check against the real server.
    CCM_RECETTE_DECIMALS: int = 2

    @property
    def credentials_ready(self) -> bool:
        """True only when every credential needed for real SOAP calls is set."""
        return all(
            [
                self.CCM_URL,
                self.CCM_USERNAME,
                self.CCM_PASSWORD,
                self.CCM_PRIVATE_KEY,
            ]
        )


settings = Settings()
