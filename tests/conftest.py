import pytest
from sparkenv import get_spark


@pytest.fixture(scope="session")
def spark():
    session = get_spark("boma-tests")
    session.sparkContext.setLogLevel("OFF")
    yield session
    session.stop()
