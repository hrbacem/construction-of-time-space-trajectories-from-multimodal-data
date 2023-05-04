from Generators.ITrajectoryGeneratorNode import * 
from Generators.TrajectoryConnector import * 
from Common.PropertiesJSON import TRAJECTORIES
from Common.Functions import *
from itertools import combinations
from Comparators.ComparatorBuilder import * 
from Structures.ObjectComparison import * 

class TrajectoriesToTrajectories(ITrajectoryGeneratorNode,TrajectoryConnector):

    def __init__(self,config,builder):
        ITrajectoryGeneratorNode.__init__(self,config,builder)
        self.params = TRAJECTORIES(config)

    def getLabel(self):
        return "TRAJECTORIES TO TRAJECTORIES"

    def _splitByGridAndTime(self,trajectorie,comparator):
        """Split trajectories to grid and compare trajectories in cells with neighbourhood. Return compared trajectories."""
        #Split trajectories into grid, but one for start and one for end. 
        numberOfGridParts = self.params.splitByGrid.numberOfGridParts
        windowsSize = self.params.splitByGrid.windowsSize
        if(numberOfGridParts>windowsSize):
            height = self.cache.cameraProperties.height
            width = self.cache.cameraProperties.width
            nogW = numberOfGridParts
            nogH = numberOfGridParts
            hBound = height / nogH
            wBound = width / nogW
            startGrid = [[[] for i in range(0,nogH)]  for k in range(0,nogW)]
            endGrid = [[[] for i in range(0,nogH)]  for k in range(0,nogW)]
            #GRID CREATED
            
            #Sort trajector
            for traj in trajectorie:
                startTime, startX, startY = traj.getBeginPoint()
                endTime, endX, endY = traj.getEndPoint()
                startGrid[int(startX//wBound)][int(startY//hBound)].append(traj)
                endGrid[int(endX//wBound)][int(endY//hBound)].append(traj)

            bound = numberOfGridParts
            size = windowsSize
            

            #Compare trajectories that start in cell with trajectories ending in the neighbourhood
            compared = []
            for x in range(0,bound):
                for y in range(0,bound):
                    startArray = startGrid[x][y]
                    for px in range(0,size-max(0,x+size-bound)):
                        for py in range(0,size-max(0,y+size-bound)):
                            compared.extend([c for traj1 in startArray for traj2 in endGrid[x+px][y+py] if( c := self._compareTrajectoriesTime(traj1,traj2,comparator))])
                    
                    for px in range((-size+1)-min(0,x-(size-1)),0):
                        for py in range(1,size-max(0,y+size-bound)):
                            compared.extend( [c for traj1 in startArray for traj2 in endGrid[x+px][y+py] if( c := self._compareTrajectoriesTime(traj1,traj2,comparator))])
            return compared
        else:
            #Compare all trajectories with each other
            compared = [c for traj1, traj2 in combinations(trajectorie, 2)if( c := self._compareTrajectories(traj1, traj2,comparator))]

    def _compareTrajectoriesTime(self,traj1,traj2,comparator):
        """Compare trajectories and verifies that the trajectories are in the correct order"""
        if(traj2.getEndTime()<traj1.getBeginTime()):
            return self._compareTrajectories(traj1,traj2,comparator)
        return None
        
    def _compareTrajectories(self,traj1,traj2,comparator):
        """"Compare trajectories and filter out invalid"""
        isValid, comparison = comparator.compare(traj1,traj2)
        if(isValid):
            com = ObjectComparison(traj1,traj2,comparison, isValid)
            com.setClassification(comparator.generateClassification(com.getComparison))
            if(comparator.checkTreshold(com.getClassification)):
                return com
        return None
    
    def _connectTrajectoriesBasic(self,traj,compared,comparator):      
        sortedCom = sorted(compared, key = lambda comp: comp.getClassification, reverse=True)
                       
        detToTraj = self.connectTrajectoriesGeneric(sortedCom)
            
        #Filter out Empty trajectories
        trajectories = [t for t in set(detToTraj.values()) if not t.isEmpty()]
        
        logging.debug("FROM TRAJECTORIES")
        usedTraj = detToTraj.keys()
        logging.debug("Trajectory : Start:"+str(len(traj))+" USED:"+str(len(usedTraj)))
        logging.debug("GeneratedTrajectories: "+str(len(trajectories)))
        trajectories = trajectories + list(traj-usedTraj) #PRIDAM TY TRAJEKTROIE CO NEBYLI NIJAK SPOJENY
        logging.debug("AFTER APPENDING OF UNUSED:"+str(len(trajectories)))
        return trajectories

    def _concatTrajectories(self,trajectories,config,partes = -1,depth = -1):
        if(partes == None or partes<=1): #DO ALL SUBTRAJECTORIES AT ONCE
            logging.info("Size of trajectories chunk is "+str(len(trajectories)))
            tr = [item for sublist in trajectories for item in sublist]
            comparatorTraj = ComparatorBuilder(self.params.comparators,self.params.classify)
            compared = [c for traj1, traj2 in combinations(tr, 2)if( c := self._compareTrajectories(traj1, traj2,comparatorTraj))]
            trajs = self._connectTrajectoriesBasic(tr,compared,comparatorTraj)
        else:
            #Compare a few chunks and merge them into the newone
            if(depth==None):
                depth = -1
            depth = depth-1
            chunks = list(split(trajectories,partes))
            newChunks = [self._concatTrajectories(chu,config) for chu in chunks]
            # IF There is only one big chunk or depth is 0 -> We are going to end and return list of trajectories
            #otherwise we are going to recursively concat   
            if(len(newChunks)==1 or depth == 0):
                trajs = [item for sublist in newChunks for item in sublist]
            else:
                trajs = self._concatTrajectories(newChunks,config,partes,depth) 
        return trajs

    def generateGroups(self,conf,cache):
        frames = cache.frames
        self.cache = cache
                
        trajectories = self.generateInputGroups(cache)
        done = False
        
        #Generate trajectories based on the grid
        if(self.params.splitByGrid):
            #Generate Comparisons by splitting to the grid
            trajectories = flatten(trajectories)
            comparatorTraj = ComparatorBuilder(self.params.comparators,self.params.classify)
            compared = self._splitByGridAndTime(trajectories,comparatorTraj)
            trajs = self._connectTrajectoriesBasic(trajectories,compared,comparatorTraj)
            done = True

        #Generate trajectories by chunks
        if(not done and self.params.splitByChunks):
            #split trajectories to chunks and concat them by chunks
            splitByChunks = self.params.splitByChunks
            chunkSize = splitByChunks.chunkSize
            depth = splitByChunks.depth
            connectSize = splitByChunks.connectSize  
            result = flatten(result)
            result = sorted(result, key=lambda item: item.getBeginTime() )
            result = split(result,chunkSize)
            trajs = [self._concatTrajectories(trajectories,conf,connectSize,depth)]
            done = True
     
        #Generate trajectories from all trajectories at once
        if(not done):
            trajs = [self._concatTrajectories(trajectories,conf,-1,-1)]

        [traj.buildFeatures() for traj in flatten(trajectories)]
        return trajs
