# ///////////////////////////////////////////////////////////////////////////
# @file: create_app.py
# @time-created: 2023/03/19
# ///////////////////////////////////////////////////////////////////////////

# ///////////////////////////////////////////////////////////////////////////
# imports
import pytest
from app import create_app
# ///////////////////////////////////////////////////////////////////////////


@pytest.fixture(scope='session')
def application_service():
    """Create and configure a new app instance for each test."""
    app, pool = create_app()

    from services.application.app.payment_views import payment_views
    from services.application.app.admin_views import admin_views
    from services.application.app.app_views import app_views

    app.register_blueprint(payment_views)
    app.register_blueprint(admin_views)
    app.register_blueprint(app_views)

    yield app
