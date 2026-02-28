import mysql.connector

def get_db():
    connection = mysql.connector.connect(
        host='localhost',
        user='root',
        password='MySQL.6299',
        database='medilink'
    )
    return connection