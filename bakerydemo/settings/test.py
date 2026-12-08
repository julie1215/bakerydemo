"""Settings for the feature tests (bakerydemo/tests).

The tests run against a fresh copy of the real database, so that "the data is
unchanged" is checked by the same tests, before and after the upgrade.

    python manage.py test bakerydemo.tests --settings=bakerydemo.settings.test --keepdb

--keepdb makes Django use the copy as-is (and apply any new migrations to it)
instead of creating an empty test database. Each test runs in a transaction that
is rolled back, and the copy is replaced on every run, so the real DB is never written.
"""
import shutil

from .dev import *  # noqa: F403, F401

_real_db = os.path.join(BASE_DIR, 'bakerydemodb')  # noqa: F405
_test_db = os.path.join(BASE_DIR, 'bakerydemodb-test')  # noqa: F405
shutil.copyfile(_real_db, _test_db)

DATABASES['default']['TEST'] = {'NAME': _test_db}  # noqa: F405
REAL_DB_PATH = _real_db
