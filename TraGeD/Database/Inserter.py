import psycopg2
from Common.PropertiesJSON import *
from Common.Functions import *
from Database.DBConnector import *

class Inserter:
    #This class is mostly reused from the original project Trajan. Remaked to our needs.
    def __init__(self, camera, model_id: int = None, description: str = '', generator: str = '', options: str = '', upload_smooth=False):
        """Create connection to the database, and prepare to insert new data to the tdatabase."""
        self.is_new = True
        self._detection_table = 'traj_detection'
        self._models_table = 'traj_model'
        self._smooth_table = 'traj_smooth'
        self._traj_table = 'traj'
        self._camera = camera
        self._upload_smooth = upload_smooth
        self._conn = psycopg2.connect(dbname="CENSORED", user="CENSORED", password="CENSORED",
                                      host="videolytics.ms.mff.cuni.cz")
        self._cur = self._conn.cursor()
        self._set_model(model_id, description, generator, options)
        logging.info('Model_id = %d' % self._model_id)

    def _set_model(self, model_id, description, generator, options):
        if model_id is not None and model_id > 0:
            # check if exist
            query = "SELECT options FROM %s WHERE id=%s" % (self._models_table,(str(model_id))) 
            self._cur.execute(query)
            fetch = self._cur.fetchone()
            if fetch is not None:
                self._model_id = model_id
                self._options = fetch[0]
                return
            else:
                error("In database is no model %s."%model_id)
        # create new model with description
        self._cur.execute(
            "INSERT INTO %s (description, generator, options, feature_type) VALUES (%%s, %%s, %%s, 2) RETURNING id" % self._models_table,
            [description,generator,options])
        self._model_id = self._cur.fetchone()[0]
        self._conn.commit()


    def set_model_description(self, text, add: bool):
        if add:
            self._cur.execute("SELECT description FROM %s WHERE id=%d" % (self._models_table, self._model_id))
            description = text + '\n' + self._cur.fetchone()[0]
            self._cur.execute("UPDATE %s SET description=%%s WHERE id=%d"
                              % (self._models_table, self._model_id), [description])
        else:
            self._cur.execute("UPDATE %s SET description=%%s WHERE id=%d"
                              % (self._models_table, self._model_id), [text])
        self._conn.commit()

    def insert_detections(self, values: str):
        self._cur.execute("INSERT INTO %s (traj, detection) VALUES %s" % (self._detection_table, values))
        self._conn.commit()

    def insert_smooth_centroids(self, values: str):
        self._cur.execute("INSERT INTO %s (traj, frame, x, y) VALUES %s"
                          % (self._smooth_table, values))
        self._conn.commit()

    def get_model_id(self):
        return self._model_id

    def get_options(self):
        return self._options

    def get_new_traj_id(self):
        self._cur.execute("INSERT INTO %s (traj_model, camera) VALUES (%d, %d) RETURNING id"
                          % (self._traj_table, self._model_id, self._camera))
        id = self._cur.fetchone()[0]
        self._conn.commit()
        return id

    def _commit(self):
        self._conn.commit()
    
    def storeTrajectories(self,trajectories):
        """Store trajectories in the database."""
        for traj in trajectories:
            id = self.get_new_traj_id()
            traj.id= id
            dets = traj.getDetectionsId()
            makeStr = lambda det : "( %s, %s)"%(id,det)
            strValues = ','.join(map(makeStr,dets))
            self.insert_detections(strValues)

            dets = traj.detections
            makeStr = lambda det : "( %s, %s, %s, %s)"%(id,det.frame,det.center_x,det. center_y)
            strValues = ','.join(map(makeStr,dets))

            self.insert_smooth_centroids(strValues)
        self._commit()
        

