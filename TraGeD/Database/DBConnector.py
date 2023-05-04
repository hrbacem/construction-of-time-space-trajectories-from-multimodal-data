import psycopg2

class Connector:
    def __init__(self):
        self.conn = self._getConnector()

    def _getConnector(self):
        return psycopg2.connect(dbname="CENSORED"
                            , user="CENSORED"
                            , password="CENSORED"
                            , host="videolytics.ms.mff.cuni.cz"
                            )
    def getCursor(self):
        return self.conn.cursor()
    
    def commit(self):
        self.conn.commit()
    
    def executeQuery(self,query):     
        cur = self.conn.cursor()
        cur.execute(query)
        self.conn.commit()

    def fetchResults(self,query):
        cur = self.conn.cursor()
        cur.execute(query)   
        results = cur.fetchall()
        return  results

    def __del__(self):
        self.conn.close()

class SingletonConnector:
    __instance = None
    @staticmethod 
    def getInstance():
        if SingletonConnector.__instance == None:
            SingletonConnector()
        return SingletonConnector.__instance

    def __init__(self):
        if SingletonConnector.__instance != None:
            raise Exception("This class is a singleton!")
        else:
            SingletonConnector.__instance = Connector()