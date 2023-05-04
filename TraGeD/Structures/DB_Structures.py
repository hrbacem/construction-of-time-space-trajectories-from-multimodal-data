from Database.DBConnector import *
from PIL import Image
import math
from Structures.IStructures import IUnit
from Structures.IStructures import IGroup
import numpy as np
     
class Base:
    def __init__(self,data):
         self.id = data[0]

    def print(self):
        print(', '.join("%s: %s" % item for item in vars(self).items()))
        
    def __str__(self):
        return ', '.join("%s: %s" % item for item in vars(self).items())

class BasicQuery:
    def __init__(self):
        self.con = SingletonConnector.getInstance()

    def getSingleCamera(self,camera):
        data = self.con.fetchResults("SELECT * FROM camera WHERE id = %s LIMIT 1" % camera)
        if(data is None or len(data)<1):
            return None
        return Camera(data[0])

    def getSingleFrame(self,frame):
        data = self.con.fetchResults("SELECT * FROM frame WHERE id = %s LIMIT 1" % frame)
        if(data is None or len(data)<1):
            return None
        return Frame(data[0])
    
    def getSingleDetection(self,detection):
        data = self.con.fetchResults("SELECT * FROM detection WHERE id = %s LIMIT 1" % detection)
        if(data is None or len(data)<1):
            return None
        return Detection(data[0])        

class Frame(Base):
    def __init__(self,data):
        self.id = data[0]
        self.camere = data[1]
        self.timestamp = data[2]
        self.sequence_number = data[3]
        self.detections = []
        self.refCamera = None

    def loadDetections(self,classes=None):
        con = SingletonConnector.getInstance()
        query = "SELECT * FROM detection WHERE frame = %s" % self.id
        if(classes is not None):
            query += " AND class IN %s"%("(\'"+"\',\'".join(classes)+"\')")
            
        detections = con.fetchResults(query)
        for d in detections:
            det = Detection(d)
            self.detections.append(det)
            det.setRefFrame(self)
            
    def loadDetectionsWithNoImgs(self,classes=None):
        con = SingletonConnector.getInstance()
        query = "SELECT id,frame,class,\"left\",\"top\",\"right\",\"bottom\",Null,Null,conf FROM detection WHERE frame = %s" % self.id
        if(classes is not None):
            query += " AND class IN %s"%("(\'"+"\',\'".join(classes)+"\')")

        detections = con.fetchResults(query)
        for d in detections:
            det = Detection(d)
            self.detections.append(det)
            det.setRefFrame(self)        
    

    def getImages(self):
        images = [] 
        for d in self.detections:
            images.append(Image.fromarray(d.image))
        return images

    @property
    def getSequenceNum(self):
        return self.sequence_number

    @property
    def getTimestamp(self):
        return self.timestamp

    def setRefCamera(self,camera):
        self.refCamera = camera
    
    def getRefCamera(self):
        return self.refCamera

class Camera(Base):
    def __init__(self,data):
        self.id = data[0]
        self.name = data[1]
        self.ip = data[2]
        self.port = data[3]
        self.codec = data[4]
        self.fps = data[5]
        self.height = data[6]
        self.width = data[7]
        self.frames = []

    @property
    def shape(self):
        return [self.width, self.height]

    def loadFrames(self, limit = -1):
        con = SingletonConnector.getInstance()
        query = ("SELECT * FROM frame WHERE camera = %s" % self.id)
        if(limit > 0):
            query += " LIMIT %i"% limit
        frames = con.fetchResults(query)
        for d in frames:
            self.frames.append(Frame(d)) 
            
    def loadFramesAndDetectionsWithNoImgs(self, limit = -1, offset = 0,persec = None,classes = None):
        con = SingletonConnector.getInstance()
        query = ("SELECT * FROM frame WHERE camera = %s" % self.id)
        query += " ORDER BY ID"
        if(limit > 0):
            query += " LIMIT %i"% (limit+offset)
       
        frames = con.fetchResults(query)
        frames = sorted(frames, key= lambda f: f[2])
        if offset > 0 : 
            if limit > 0 : 
                frames = frames[-limit:] 
            else: 
                if(len(frames) > offset ):
                    frames = frames[-(len(frames)-offset):]
                else:
                    []
        
        if persec != None and persec > 0:
            usedFrames = {}
            for f in frames:
                dt = Frame(f).getTimestamp
                dt = dt.replace(microsecond=0)
                if(dt not in usedFrames):
                    usedFrames[dt] = []
                usedFrames[dt].append(f)
                                   
            newFrames = []
            for us in usedFrames:
                frms = usedFrames[us]
                sz = len(frms)
                div = sz//persec
                if(div == 0 ):
                    div = len(frms)
                for i in range(0,sz):
                    if((sz-i)%div == 0):
                        newFrames.append(frms[i])
            frames = newFrames
        
        for d in frames:
            f = Frame(d)
            self.frames.append(f)
            f.setRefCamera(self) 
            f.loadDetectionsWithNoImgs(classes)

    def loadFramesAndDetections(self, limit = -1, offset = 0,persec = None,classes = None):
        con = SingletonConnector.getInstance()
        query = ("SELECT * FROM frame WHERE camera = %s" % self.id)
        query += " ORDER BY ID"
        if(limit > 0):
            query += " LIMIT %i"% (limit+offset)
       
        frames = con.fetchResults(query)
        frames = sorted(frames, key= lambda f: f[2])
        if offset > 0 : 
            if limit > 0 : 
                frames = frames[-limit:] 
            else: 
                if(len(frames) > offset ):
                    frames = frames[-(len(frames)-offset):]
                else:
                    []
        
        if persec != None and persec > 0:
            usedFrames = {}
            for f in frames:
                dt = Frame(f).getTimestamp
                dt = dt.replace(microsecond=0)
                if(dt not in usedFrames):
                    usedFrames[dt] = []
                usedFrames[dt].append(f)
                                   
            newFrames = []
            for us in usedFrames:
                frms = usedFrames[us]
                sz = len(frms)
                div = sz//persec
                if(div == 0 ):
                    div = len(frms)
                for i in range(0,sz):
                    if((sz-i)%div == 0):
                        newFrames.append(frms[i])
            frames = newFrames
        
        for d in frames:
            f = Frame(d)
            self.frames.append(f)
            f.setRefCamera(self) 
            f.loadDetections(classes)


    def loadFramesAndDetectionsPerSecond(self, sec = 1, time = -1):
        con = SingletonConnector.getInstance()
        query = ("SELECT * FROM frame WHERE camera = %s" % self.id)
        usedFrames = {}
        frames = con.fetchResults(query)
        for d in frames:
            f = Frame(d)
            dt = f.getTimestamp
            dt = dt.replace(microsecond=0)
            if(dt in usedFrames):
                used = usedFrames[dt]
            else:               
                usedFrames[dt] = 0 
                used = 0
                loadedTime = loadedTime + 1 
            if used < sec :
                self.frames.append(f) 
                f.loadDetections()
                usedFrames[dt] = used + 1
            if(time >= 0 and loadedTime>time and used >= sec ):
                break

class Detection(Base,IUnit):

    def __init__(self,data):
        IUnit.__init__(self)
        self.id = data[0]
        self.frame = data[1]
        self.class_ = data[2]
        self.left = data[3]
        self.top = data[4]
        self.right = data[5]
        self.bottom = data[6]
        self.feature = data[7]
        self.crop = data[8]
        self.conf = data[9]
        self.source = "UNKNOWN" 

        
    def constructFromInterdetection(data):
        id = data[0]
        frame = data[1]
        class_ = data[2]
        left = data[3]
        top = data[4]
        right = data[5]
        bottom = data[6]
        crop = data[7]

        origin = data[8]
        generation = data[9]
        trajectory = data[10]
        detection = Detection([id,frame,class_,left,top,right,bottom,None,crop,None])
        detection.trajectory = trajectory
        detection.generation = generation
        detection.origin = origin  
        return detection        
        
    @property
    def dimensions(self):
        return np.array([self.bottom - self.top, self.right - self.left], dtype=np.uint32)

    @property
    def width(self):
        return self.right - self.left

    @property
    def height(self):
        return self.bottom - self.top

    @property
    def position(self):
        return np.array([self.left, self.top], dtype=np.uint32)

    @property
    def image(self):
        return np.frombuffer(self.crop, dtype=np.uint8).reshape(*self.dimensions, 3)

    @property
    def center_x(self):
        return (self.left + self.right) / 2

    @property
    def center_y(self):
        return (self.bottom + self.top) / 2
    
    @property
    def center_point(self):
        return (((self.left + self.right) / 2),((self.bottom + self.top) / 2))
    
    @property
    def center_point_rounded(self):
        return (int((self.left + self.right) / 2),int((self.bottom + self.top) / 2))

    @property
    def center(self):
        return np.array([self.center_x, self.center_y])
    
    def getClass(self):
        return self.class_

    def show(self):
        img = Image.fromarray(self.image, 'RGB')
        img.show()
        
    def saveImg(self,file=None):
        if(not file):
            file = "img"+str(self.id)+".png"
        img = Image.fromarray(self.image, 'RGB')
        img.save(file,"PNG")
    
    def img(self):
        img = Image.fromarray(self.image)
        return img

    def setRefFrame(self,frame):
        self.refFrame = frame

    def getRefFrame(self):
        return self.refFrame

    def areUnitsConnectable(self,unit)-> bool:
        return self.getRefFrame().getSequenceNum != unit.getRefFrame().getSequenceNum
    
    def setSource(self,source):
        self.source = source

class BuildingTree:

    def __init__(self):
        self.parts = []

    def addDetection(self,detection):
        self.parts.append(detection)
    
    def addBuildingTree(self,tree):
        self.parts.append(tree.parts)

class Trajectory(Base,IGroup):
    def __init__(self,id):
        IGroup.__init__(self)
        self.id = id
        self.detections = []
        self.isModified = True
        self.buildingTree = BuildingTree()
        

    def addUnit(self,detection):
        if not (detection in self.detections) :
            self.detections.append(detection)
            self.buildingTree.addDetection(detection)
        self.isModified = True

    def removeUnit(self,detection):
        if detection in self.detections :
            self.detections.remove(detection)
        self.isModified = True

    def removeDetectionById(self,id):
        self.detections = [det for det in self.detections if det.id!=id]
        self.isModified = True

    def sortDetections(self):
        self.detections = sorted(self.detections, key= lambda d: d.id)

    def getImages(self):
        images = [] 
        self.detections = sorted(self.detections, key= lambda d: d.id)
        for d in self.detections:
            images.append(Image.fromarray(d.image))
        return images

    def containsId(self,id):
        for d in self.detections:
            if(d.id == id):
                return True
        return False

    def getCentroids(self):
        centroids = [] 
        for d in self.detections:
            centroids.append(d.center)
        return centroids

    def getDetectionBySequenceNumber(self,seqNum):
        for d in self.detections:
            if(d.getRefFrame().getSequenceNum==seqNum):
                return d
        return None 

    def isUnitAddable(self,det):
        seq_n = det.getRefFrame().getSequenceNum
        for sn in self.getSequenceNumbers():
            if(seq_n == sn):
                return False
        return True

    def getSequenceNumbers(self):
        seq = [] 
        for d in self.detections:
            seq.append(d.getRefFrame().getSequenceNum)
        return seq

    def absorbGroup(self,absorbed):
        self.buildingTree.addBuildingTree(absorbed.buildingTree)
        for det in absorbed.detections :
            if(det not in self.detections):
                self.isModified = True
                self.addUnit(det)
        absorbed.detections.clear()
        self.buildFeatures()

    def areGroupsMergable(self,traj2):
        if(not self.getSequenceNumbers() or not traj2.getSequenceNumbers()):
            return True
        inter = set(self.getSequenceNumbers()).intersection(traj2.getSequenceNumbers()) ## CASY CO JSOU V OBOU 
        if(len(inter)==0): # PRAZDNY SEZNAM -> MOHU   
            return True
        for seqNum in inter:
            if(self.getDetectionBySequenceNumber(seqNum)!=traj2.getDetectionBySequenceNumber(seqNum)) :
                return False
        return True

    def setExpectedClass(self):
        classes = {}
        for d in self.detections :
            if(d.getClass() in classes):
                classes[d.getClass()]=classes[d.getClass()]+1
            else:
                classes[d.getClass()]=1
        if(bool(classes)):
            clss = max(classes, key=classes.get)
        else :
            clss = None
        self.trajClass = clss

    def isEmpty(self):
        return not(len(self.detections)>0)

    def setDirection(self):
        sx = 0
        sy = 0
        for i in range(1,len(self.detections)) :
            sx += self.detections[i].center[0] - self.detections[i-1].center[0]
            sy += self.detections[i].center[1] - self.detections[i-1].center[1]
        self.direction=[sx,sy]

    def setVelocity(self):
        if(len(self.detections)==0):
            return None
        dist = 0
        ti = self.detections[len(self.detections)-1].getRefFrame().timestamp - self.detections[0].getRefFrame().timestamp
        for i in range(1,len(self.detections)) :
            x = abs(self.detections[i].center[0] - self.detections[i-1].center[0])
            y = abs(self.detections[i].center[1] - self.detections[i-1].center[1])
            dist += math.sqrt(x**2+y**2) 
        self.velocity=[dist,ti]

    def setSize(self):
        if(len(self.detections)==0):
            return
        x = 0
        y = 0 
        for d in self.detections :
            x += d.width
            y += d.height
        self.imgWidth = x/len(self.detections)
        self.imgHeight = y/len(self.detections)

    def setHistogram(self): # FOR NOW - USE JUST FIRST IMG
        avg = None
        if(len(self.detections)==0):
            return
        for d in self.detections :
            if(avg == None):
                avg = Image.fromarray(d.image).histogram()
            else:
                v = 1
                avg = list(map(lambda a,b: (a+b), avg, Image.fromarray(d.image).histogram()))
        for i in range(0,len(avg)):
            avg[i] = avg[i]/len(self.detections)
        self.avg = avg

    def buildFeatures(self):
        if(not self.isModified):
            return
        self.resetCache() #RESET CACHE
        self.sortDetections() 
        self.setExpectedClass()
        self.setDirection()
        self.setVelocity()
        self.setSize()
        self.setHistogram()
        self.isModified = False


    def generateArtifacts(self):
        #ROZSEKAT NA MALE CASTI A PRO CASTI VYGENEROVAT NEJAKE VLASTNOSTI - SMER, JEJICH ID ATD....
        return 

    def getBeginPoint(self):
        return self.detections[0].getRefFrame().timestamp, self.detections[0].center_x, self.detections[0].center_y 

    def getBeginTime(self):
        return self.detections[0].getRefFrame().timestamp 

    def getEndPoint(self):
        return self.detections[-1].getRefFrame().timestamp, self.detections[-1].center_x, self.detections[-1].center_y

    def getEndTime(self):
        return self.detections[-1].getRefFrame().timestamp 

    def getStartImgs(self,size):
        imgs = self.getImages()
        if(size > len(self.detections)):
            return imgs
        return imgs[:size]

    def getEndImgs(self,size):
        imgs = self.getImages()
        if(size > len(self.detections)):
            return imgs
        return imgs[-size:]
    
    def getMiddleImgs(self,size):
        imgs = self.getImages()
        if(size > len(self.detections)):
            return imgs
        halfs = int((len(self.detections)-size)/2)
        i = imgs[halfs:-halfs] 
        return i

    def getDetectionsId(self):
        extr = lambda det: det.id
        return map(extr,self.detections)

    def getBeginDetection(self):
        return self.detections[0]
    
    def getEndDetection(self):
        return self.detections[-1]

    def getPoints(self,start=-1,end=-1):
        if(start == -1):
            start = self.getBeginTime()
        
        if(end == -1):
            end = self.getEndTime()

        if(len(self.detections)<=0):
            error("SHOULD NOT HAPPEND")
        if(end == -1 and start==1):
            return [(det.center_x,det.center_y) for det in self.detections]
        points = [(det.center_x,det.center_y) for det in self.detections if(det.getRefFrame().timestamp >= start and det.getRefFrame().timestamp <= end)]
        
        if(len(points)<1):
            if(start<=self.getBeginTime()):
                det = self.detections[0]
            else:
                det = self.detections[-1]
            points.append((det.center_x,det.center_y))
        return points      

    def getAvgHistogram(self):
        return self.avg

    def getAvgWidth(self):
        return self.imgWidth

    def getAvgHeight(self):
        return self.imgHeight
        
    def getAvgSize(self):
        return (self.imgHeight+self.imgWidth)/2

    def getClass(self):
        return self.trajClass
