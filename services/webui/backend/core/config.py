import os
import secrets
import logging
import sys
from pathlib import Path
from dotenv import load_dotenv

ROOT_DIR = Path(__file__).parent.parent
load_dotenv(ROOT_DIR / '.env')

# Application settings
# SECURITY: the JWT secret must come from the environment in production.
# A placeholder/missing secret fails closed: the process refuses to start
# unless PEON_ENV explicitly marks a non-production environment
# ('development' or 'test'), in which case a random per-process secret is
# generated so the app is still usable locally (tokens invalidate on restart).
_PLACEHOLDER_SECRET = 'your-secret-key-change-in-production'
_NON_PROD_ENVS = {'development', 'dev', 'test', 'local'}


def _resolve_secret_key() -> str:
    configured = os.environ.get('SECRET_KEY', '').strip()
    env = os.environ.get('PEON_ENV', '').strip().lower()
    if configured and configured != _PLACEHOLDER_SECRET:
        return configured
    if env in _NON_PROD_ENVS:
        logger = logging.getLogger(__name__)
        logger.warning(
            "SECRET_KEY is not set (or is the placeholder) and PEON_ENV=%s; "
            "using a random per-process JWT secret. Set SECRET_KEY for production.",
            env,
        )
        return secrets.token_hex(32)
    raise RuntimeError(
        "Refusing to start: SECRET_KEY is not set or is still the placeholder. "
        "Set the SECRET_KEY environment variable to a long random value. "
        "(Set PEON_ENV=development only for local development.)"
    )


SECRET_KEY = _resolve_secret_key()
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24  # 24 hours

# Background sync interval (5 minutes)
SYNC_INTERVAL = 300

# CORS settings: explicit origins only. '*' is rejected at parse time so a
# misconfiguration can never silently re-open the API to all browsers.
# Default to the common local development origins; production deployments
# should set CORS_ORIGINS to the exact webui origin(s).
_DEFAULT_CORS_ORIGINS = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
    "http://localhost:8001",
    "http://127.0.0.1:8001",
]


def _resolve_cors_origins() -> list:
    raw = os.environ.get('CORS_ORIGINS')
    if raw is None:
        return list(_DEFAULT_CORS_ORIGINS)
    origins = [o.strip() for o in raw.split(',') if o.strip()]
    if '*' in origins:
        logging.getLogger(__name__).warning(
            "CORS_ORIGINS contains '*', which is unsafe with credentials; "
            "falling back to an explicit origin list. Set CORS_ORIGINS to exact origins."
        )
        origins = [o for o in origins if o != '*']
    return origins


CORS_ORIGINS = _resolve_cors_origins()

# Rate limiting (in-memory, per process). Values are (max requests, window seconds).
LOGIN_RATE_LIMIT = (int(os.environ.get('PEON_LOGIN_RATE_LIMIT', '10')), 60)        # per IP
CHAT_MESSAGE_RATE_LIMIT = (int(os.environ.get('PEON_CHAT_RATE_LIMIT', '10')), 10)  # per user, per WS/HTTP
NOTIFICATION_RATE_LIMIT = (int(os.environ.get('PEON_NOTIFY_RATE_LIMIT', '5')), 60) # per admin user

# Feature flags (stored in DB, defaults here)
DEFAULT_FEATURES = {
    'online_users': True,
    'chat': True,
    'gaming_sessions': True,
    'server_stats': True,
}

# Role permissions
ROLE_PERMISSIONS = {
    'admin': {
        'can_manage_users': True,
        'can_manage_orchestrators': True,
        'can_manage_servers': True,
        'can_manage_sessions': True,
        'can_moderate_chat': True,
        'can_view_servers': True,
        'can_view_audit_log': True,
    },
    'moderator': {
        'can_manage_users': False,
        'can_manage_orchestrators': False,
        'can_manage_servers': False,
        'can_manage_sessions': True,
        'can_moderate_chat': True,
        'can_view_servers': True,
        'can_view_audit_log': False,
    },
    'user': {
        'can_manage_users': False,
        'can_manage_orchestrators': False,
        'can_manage_servers': False,
        'can_manage_sessions': False,
        'can_moderate_chat': False,
        'can_view_servers': True,
        'can_view_audit_log': False,
    }
}

# Configure logging to stdout for container compatibility
def setup_logging():
    """Configure logging to stdout for container environments"""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.StreamHandler(sys.stdout)
        ]
    )
    # Ensure all loggers output to stdout
    for handler in logging.root.handlers[:]:
        logging.root.removeHandler(handler)
    
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s'))
    logging.root.addHandler(handler)
    logging.root.setLevel(logging.INFO)

# Settings object for easy access
class Settings:
    SECRET_KEY = SECRET_KEY
    ALGORITHM = ALGORITHM
    ACCESS_TOKEN_EXPIRE_MINUTES = ACCESS_TOKEN_EXPIRE_MINUTES
    SYNC_INTERVAL = SYNC_INTERVAL
    CORS_ORIGINS = CORS_ORIGINS
    ROOT_DIR = ROOT_DIR
    
settings = Settings()
