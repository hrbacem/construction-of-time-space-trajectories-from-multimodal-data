from Generators.IGroupsGenerators import * 
from Common.PropertiesJSON import LOADING
from Database.DBConnector  import SingletonConnector
from Structures.DB_Structures import Trajectory

class LoaderFromDatabase(IGroupsGenerator):

    def __init__(self,config,builder):
        IGroupsGenerator.__init__(self,config,builder)
        self.params = LOADING(config)

    def getLabel(self):
        return "LOADING TRAJECTORIES FROM DATABASE."

    def generateGroups(self,conf,cache):
        """Load trajectories from the database and merge them with loaded detections."""
        frames = cache.frames
        camera = self.params.camera
        model = self.params.model
        query = """SELECT t.id, t.traj_model, t.camera, d.traj, d.detection  
                FROM traj t JOIN traj_detection d on d.traj = t.id 
                WHERE t.camera = %d and t.traj_model = %d"""%(camera,model)
        con = SingletonConnector.getInstance()
        data = con.fetchResults(query)
        
        if(data is None or len(data)<1):
            raise "NO DATA FETCH FOR: "+query
        
        #Mapping Detection id to Detections
        detekce = {}
        for frame in frames:
            for det in frame.detections:
                detekce[det.id] = det

        #Create local trajectories
        trajektorie = {}
        for loaded in data:
            traj = loaded[0]
            det = loaded[4]
            if(det in detekce):
                d = detekce[det]
                if(traj in trajektorie):
                    trajektorie[traj].addUnit(d)
                else:
                    newTraj = Trajectory(traj)
                    trajektorie[traj] = newTraj
                    trajektorie[traj].addUnit(d)


        trajectories = set(trajektorie.values())
        [tr.buildFeatures() for tr in trajectories]
        return list(trajectories)
