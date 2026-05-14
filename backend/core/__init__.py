try:
	import pymysql
	pymysql.install_as_MySQLdb()
except Exception:
	# If pymysql isn't installed yet, importing will fail; migrations/install step will handle installation.
	pass
