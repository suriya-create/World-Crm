# Use PyMySQL (pure-Python driver) as a drop-in replacement for mysqlclient.
# This avoids needing a C++ compiler on Windows to install the MySQL driver.
import pymysql

pymysql.install_as_MySQLdb()

# Django's MySQL backend checks Database.__version__ and requires >= 2.2.1.
# PyMySQL reports an older compatibility version by default, so override it here.
pymysql.version_info = (2, 2, 4, "final", 0)
