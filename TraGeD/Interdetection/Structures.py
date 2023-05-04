from enum import Enum
from PIL import Image
import cv2
from Database.DBConnector  import * 
import numpy as np

class Visibility(Enum):
    Visible = 1
    Hiden = 2
    Unknown = 3
    
class Origin(Enum):
    Unknown = 1
    Original = 2
    Interpolated = 3
    Exterpolated = 4 
    Rematched = 5
    
    

class ExtendedTrajectory:
    def __init__(self,id,detections):
        self.id = id
        self.detections = sorted(detections, key= lambda x:x.timestamp)
        self.generated = {}
        self.rematched = []
           
    @property
    def backGeneratedDets(self):
        detections = []
        for key,dets in self.generated.items():
            detections.extend(dets)
        return detections
    
    def getClass(self):
        cls = {}
        for d in self.detections:
            if d.class_ not in cls:
                cls[d.class_] = 1
            else:
                cls[d.class_] = 1 + cls[d.class_]
        return max(cls.items(),key= lambda x:x[1])[0]
             
    def makeFrameOffset(self,offset):
        [d.setRealFrame(d.frame - offset) for d in self.backGeneratedDets]
        
        for d in self.detections:
            d.real_frame = (d.frame - offset)
    
    def storeTo(self,storage):
        backGenerated = [d.toDict() for d in self.backGeneratedDets]
        detections = [
            Interdetection(
                d.center_x,
                d.center_y,
                d.frame,
                (d.timestamp.timestamp() * 1000),
                d.width,
                d.height,
                Visibility.Unknown,
                d.real_frame,
                Origin.Original,
                d.class_
                ).toDict() for d in self.detections]
        
        unmatched = [
            Interdetection(
                d.center_x,
                d.center_y,
                d.frame,
                (d.timestamp.timestamp() * 1000),
                d.width,
                d.height,
                Visibility.Unknown,
                d.real_frame,
                Origin.Rematched,
                d.class_
                ).toDict() for d in self.rematched]
        
        storage[self.id] = backGenerated+detections+unmatched
        
    def addGeneratedDetections(self,name,detections):
        self.generated[name] = detections
        
    def addReMatchedDetection(self,detection):
        self.rematched.append(detection)
        
    def removeGenerated(self,generated):
        for _,generated_dets in self.generated.items():
            generated_dets.remove(generated)
            print(generated)
        
    def showInterdetections(self):
        for redetect in self.backGeneratedDets:
                print(redetect.crop.shape)
                cv2.imshow("output", redetect.crop)
                cv2.waitKey(0)
 
    def getSQLInterdetection(self,generation):
        detections = [
            (d.frame,
            d.class_,
            d._left,
            d._top,
            d._right,
            d._bottom,
            d.origin.name,
            generation,
            d.target_trajectory.id,
            psycopg2.Binary(d.crop.flatten()),
            #d.crop.tobytes()
            #json.dumps({"type":"buffer","data":byted.crop.tobytes()})
            #str(d.crop.tobytes()).encode()
            ) for d in self.backGeneratedDets] 
        return detections
                      
    def getSQLReMatched(self): 
        detections = [
            (self.id,
             d.id
            ) for d in self.rematched] 
        return detections  
class Interdetection:
    def __init__(self,
                 center_x=None,
                 center_y=None,
                 frame=None,
                 timestamp=None,
                 width=None,
                 height=None,
                 visibility=Visibility.Unknown,
                 real_frame=None,
                 origin=Origin.Unknown,
                 class_='PERSON'):
        self.center_x = center_x
        self.center_y = center_y
        self.frame = frame
        self.timestamp = timestamp
        self.width = width
        self.height = height
        self.visibility = visibility
        self.real_frame = real_frame
        self.origin = origin
        self.target_trajectory = None
        self.class_ = class_
        
        self._top = None
        self._left = None 
        self._bottom = None
        self._right = None
 
    def toDict(self):
        data = {
        "center_x": self.center_x,
        "center_y": self.center_y,
        "frame": self.frame,
        "timestamp": self.timestamp,
        "width": self.width,
        "height": self.height,
        "real_frame": self.real_frame,
        "origin": self.origin.__str__()
        }
        return data      
    
    def setRealFrame(self, real_frame):
        self.real_frame = real_frame
        
    def show(self):
        img = Image.fromarray(self.crop, 'RGB')
        img.show()
    
    @property
    def left(self):
        return self.center_x - (self.width / 2)
    
    @property
    def right(self):
        return self.center_x + (self.width / 2)
    
    @property
    def top(self):
        return self.center_y - (self.height / 2)
    
    @property
    def bottom(self):
        return self.center_y + (self.height / 2)
    
    @property
    def dimensions(self):
        return np.array([self._bottom - self._top, self._right - self._left], dtype=np.uint32)
        
import json
def storeToFile(file="output.json",storage={}):
    f = open(file, "w")
    f.write(json.dumps(storage))
    f.close() 

class TrajectoryCollector:
    def __init__(self):
        self.trajectories = []
        
    def addExtededTrajectory(self,trajectory):
        self.trajectories.append(trajectory)
        
    def storeToJson(self,output=None):
        if not output:
            output = "back_generated.json"
        storage = {}
        [trajectory.storeTo(storage) for trajectory in self.trajectories]
        storeToFile(output,storage)
        
    def storeGeneratedDetections(self,generation):
        builded_insert = []
        [builded_insert.extend(trajectories.getSQLInterdetection(generation)) for trajectories in self.trajectories]
        builded_insert = ','.join([str(r) for r in builded_insert])
        query = """INSERT INTO INTERDETECTION 
        (FRAME,CLASS,"LEFT","TOP","RIGHT",BOTTOM,ORIGIN,GENERATION,TRAJECTORY,CROP)
        VALUES
        %s;"""%(builded_insert)
        SingletonConnector.getInstance().executeQuery(query)
        
        
    def storeGeneratedDetectionsWork(self,generation):
        builded_insert = []
        [builded_insert.extend(trajectories.getSQLInterdetection(generation)) for trajectories in self.trajectories]
        conn = SingletonConnector.getInstance().conn
        cur = conn.cursor()
        for vals in builded_insert:
            cur.execute("""INSERT INTO INTERDETECTION 
            (FRAME,CLASS,"LEFT","TOP","RIGHT",BOTTOM,ORIGIN,GENERATION,TRAJECTORY,CROP)
            VALUES
            (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s);""",vals)
        conn.commit()
        
    def storeMatchedDetections(self):
        builded_insert = []
        [builded_insert.extend(trajectories.getSQLReMatched()) for trajectories in self.trajectories]
        if(len(builded_insert)<1):
            return
        builded_insert = ','.join([str(r) for r in builded_insert])
        query = """INSERT INTO TRAJ_DETECTION 
        (TRAJ,DETECTION)
        VALUES
        %s;"""%(builded_insert)
        print(query)
        SingletonConnector.getInstance().executeQuery(query)
        
    def getTrajectories(self):
        return self.trajectories
    
    def displayGeneratedInterdetections(self):
        for t in self.trajectories:
            t.showInterdetections()
    
    def getInterdetection(self):
        backGeneratedDets = []
        [backGeneratedDets.extend(t.backGeneratedDets) for t in self.trajectories]
        return backGeneratedDets
    
    def getInterdetection(self):
        backGeneratedDets = []
        [backGeneratedDets.extend(t.backGeneratedDets) for t in self.trajectories]
        return backGeneratedDets
            

