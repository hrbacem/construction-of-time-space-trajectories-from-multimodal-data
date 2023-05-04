from Generators.IGroupsGenerators import *
from Common.PropertiesJSON import *
from Common.Functions import *
from Comparators.ComparatorBuilder import *
from itertools import combinations
from Structures.ObjectComparison import * 
class DetectionsToTrajectories(IGroupsGenerator):

    def __init__(self,config,builder):
        IGroupsGenerator.__init__(self,config,builder)
        self.params = DETECTIONS(config)

    def getLabel(self):
        return "DETECTIONS GENERATOR"

    def _createFeatures(self,trajectories):  
        [traj.buildFeatures() for traj in trajectories]
        return trajectories

    def _compareTwoDetections(self,det1,det2,comparator):    
        """Compare two detections and filter out bad. If succed return ObjectComparison otherwise return None"""   
        if(det1.getRefFrame().getSequenceNum != det2.getRefFrame().getSequenceNum) :
            isValid, comparison = comparator.compare(det1,det2)
            if(isValid):
                com = ObjectComparison(det1,det2,comparison, isValid)
                com.setClassification(comparator.generateClassification(com.getComparison))
                if(comparator.checkTreshold(com.getClassification)):
                    return com
        return None

    def _generateComparisons(self,detections):
        """Compare detections and return a list of ObjectComparison"""
        comparator = self.comparator
        numberOfGridParts = self.params.numberOfGridParts
        
        if(numberOfGridParts>2):
            #Split video to position grid and compare only sub-windows
            nogW = numberOfGridParts
            nogH = numberOfGridParts
            height = self.cache.cameraProperties.height
            width = self.cache.cameraProperties.width
            hBound = height / nogH
            wBound = width / nogW
            gridArray = [[[] for i in range(0,nogH)]  for k in range(0,nogW)]
            #GRID CREATED
            for det in detections:
                gridArray[int(det.center_x//wBound)][int(det.center_y//hBound)].append(det)
            compared = []
            bound = numberOfGridParts
            size = 2
            for x in range(0,bound):
                for y in range(0,bound):
                    current = gridArray[x][y]
                    for px in range(0,size-max(0,x+size-bound)):
                        for py in range(0,size-max(0,y+size-bound)):
                            surrounding = gridArray[x+px][y+py]
                            if(surrounding==current):
                                compared.extend([c for det1, det2 in combinations(current, 2) if( c := self._compareTwoDetections(det1,det2,comparator))])
                            else:
                                compared.extend([c for det1 in current for det2 in surrounding if( c := self._compareTwoDetections(det1,det2,comparator))])
                    
                    for px in range((-size+1)-min(0,x-(size-1)),0):
                        for py in range(1,size-max(0,y+size-bound)):
                            surrounding = gridArray[x+px][y+py]
                            compared.extend([c for det1 in current for det2 in surrounding if( c := self._compareTwoDetections(det1,det2,comparator))])

        else:
            #Compare detections with each other
            compared = [c for det1, det2 in combinations(detections, 2) if( c := self._compareTwoDetections(det1,det2,comparator))]
        return compared
        
    def _makeTrajectories(self,frames):
        detections = []
        #CONCAT DETECTIONS FROM FRAMES
        for frame in frames :
            detections = detections + frame.detections
        #COMPARE DETECTIONS
        compared = self._generateComparisons(detections)
        sortedCom = sorted(compared, key= lambda comp: comp.getClassification, reverse=True)
        
        #Now connect we will connect detections to trajectories
        #We will pop comparison with highest confidence and (see below)
        detToTraj = {}
        while(sortedCom):
            comp = sortedCom.pop(0)
            d1 = comp.getDet1
            d2 = comp.getDet2

            #check if one of the detections is already in the trajectory
            if (d1 in detToTraj or d2 in detToTraj) : #             
                if (d1 in detToTraj and d2 in detToTraj) : 
                    #If both detections are in the trajectory we have to check if they are mergable, other wise do nothing
                    traj1 = detToTraj[d1]
                    traj2 = detToTraj[d2]
                    sn1 = traj1.getSequenceNumbers()
                    sn2 = traj2.getSequenceNumbers()
                    if(len(intersection(sn1,sn2))==0):
                        #trajectories do not contains detections from same frame -> merge
                        for detRem in traj2.detections :
                           detToTraj[detRem] = traj1  
                        traj1.absorbGroup(traj2)                        
                else:
                    #Only one detection is in the trajectorty-> get trajectory and try to add detection to it
                    if (d1 in detToTraj) :
                        traj = detToTraj[d1]
                        if(traj.isUnitAddable(d2)) :
                            traj.addUnit(d2)
                            detToTraj[d2] = traj
                    else:
                        traj = detToTraj[d2]
                        if(traj.isUnitAddable(d1)) :
                            traj.addUnit(d1)
                            detToTraj[d1] = traj
            else :
                #Detections do not have a trajectories, connect them in to the first trajectory
                if(d1.areUnitsConnectable(d2)):
                    trajectory = Trajectory(d1.id)
                    trajectory.addUnit(d1)
                    trajectory.addUnit(d2)
                    detToTraj[d1] = trajectory
                    detToTraj[d2] = trajectory
        #REmove empty trajectories  
        trajectories = [t for t in set(detToTraj.values()) if not t.isEmpty()]

        used = detToTraj.keys()
        rest = detections - used
        logging.debug("FROM DETECTIONS")
        logging.debug("Detection : Start:"+str(len(detections))+" USED:"+str(len(used))+" unused: "+str(len(rest)))
        logging.debug("GeneratedTrajectories: "+str(len(trajectories)))

        trajectories = self._createFeatures(trajectories)
        return trajectories

    def _chunksToTrajectories(self,chunks,config)->list:
        """make trajectories from each chunk and return list of trajectories"""
        comparator = ComparatorBuilder(self.params.comparators,self.params.classify)
        self.comparator = comparator
        trajectories = [self._makeTrajectories(chunk) for chunk in chunks]
        return trajectories

    def _generateChunks(self,frames,chunksSize,offset = None,overlap = 0 ):
        if(offset == None):
            #Just split frames to smaller lists 
            chunks = list(split(frames,chunksSize,overlap))
        else:
            #Create a chunks, where chunks are interlaced... 
            #EXAMPLE frames 0-11, offset is 3.
            #Chunks: [0,3,6,9]+[1,4,7,10]+[2,5,8,11] 
            chunks = []
            rf = 0
            while(True):
                if(rf<len(frames)):
                    for i in range(0,offset):
                        chunk =[]
                        for x in range(0,chunksSize):
                            ind = rf+i+x*offset
                            if((ind)<len(frames)):
                                chunk.append(frames[ind])
                            else:
                                break
                        if(chunk!=[]):
                            chunks.append(chunk)
                    rf = rf + offset*chunksSize
                else : 
                    break
        return chunks 

    def _toframesPerSecond(self,frames, persec = 1, time = -1)->list:
        """Filter out frames, to have only specified number of frames per second."""
        #The time property was used to make restriction, on the time lengh to be loaded.
        loadedTime = 0
        usedFrames = {}
        
        #Create a dictionary of list, for seconds
        for f in frames:
            dt = f.getTimestamp
            dt = dt.replace(microsecond=0)
            if(dt not in usedFrames):
                usedFrames[dt] = []
                loadedTime = loadedTime + 1
            usedFrames[dt].append(f)
                            
            if(time >= 0 and loadedTime > time ):
                break
        #Get corresponding frames 
        newFrames = []
        for us in usedFrames:
            frms = usedFrames[us]
            sz = len(frms)
            div = sz//persec
            if(div == 0 ):
                div = len(frms)
            newFrames = [frms[i] for i in range(0,sz) if((sz-i)%div == 0)] #FIX        
        logging.info("Detections are restricted by frame per second -> use: %s frames"%(str(len(newFrames))))
        return newFrames

    def _connectByDetections(self,trajectories)->list:
        """Take trajectories, and connect those, containing same detection."""
        mapping = {}
        #Create map detections to trajectories
        for chunk in trajectories:
            for trajectory in chunk:
                for detection in trajectory.detections:
                    if(detection not in mapping):
                        mapping[detection] = []
                    mapping[detection].append((trajectory,chunk))
                        
        logging.info("CONNECTING OF: %s Trajectories"%(len(mapping)))
        connected = 0
        index = 0
        #Take detections with multiple trajectories and connect themt those trajectories if possible
        for con in mapping:
            trajs =  mapping[con]
            size = len(trajs)
            if(size>1):
                connected = connected+1
                mid = size//2
                main = trajs[mid][0]
                for t in trajs :
                    traj = t[0]
                    chnk = t[1]
                    if(main != traj):
                        if(main.areGroupsMergable(traj)):
                            if(traj in chnk):
                                chnk.remove(traj)
                            main.absorbGroup(traj)
                        else:
                            raise "UNEXPECTED STATE! - MULTIPLE DETECTIONS IN ONE FRAME!"

        logging.info("CONNECTED : %s Trajectories"%(connected))
        logging.info("GENERATED : %s Trajectories"%(len(trajectories)))
        return trajectories

    def generateGroups(self,conf,cache):
        frames = cache.frames
        self.cache = cache
        chunksSize = self.params.sizeOfChunk
        offsetOfChunks = self.params.chunkOffset
        overlap = self.params.overlap
        framesPerSecond = self.params.framesPerSecond

        #If the configuration specify framesPerSecond -> trandform the data 
        if(framesPerSecond > 0):
            frames = self._toframesPerSecond(frames, framesPerSecond)      
            
        #If we should split frames to multiple chunks, because of time complexity     
        if(chunksSize == None ):
            chunks = [frames]
        else:
            chunks = self._generateChunks(frames,chunksSize,offsetOfChunks,overlap)
        
        #GENERATES FIRST TRAJECTORIES, BASED ON CHUNKS
        trajectories = self._chunksToTrajectories(chunks,conf)
        
        #IF the configuration specify overlap>0, there can be border detection in two trajectories (one from each chunk, and we can connect them together) 
        if overlap > 0 :
            tss = timePrint("TRY TO CONNECT BY DETECTIONS")
            trajectories = self._connectByDetections(trajectories)
            tss = timePrint("TRY TO CONNECT BY DETECTIONS",tss)
        return trajectories

