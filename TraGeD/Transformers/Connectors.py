from Structures.ObjectComparison import * 
from shapely.geometry import Point
from shapely.geometry.polygon import Polygon
from Transformers.ITransformer import *
from Transformers.Connectors import *
from Common.PropertiesJSON import *
from Comparators import *
from Comparators.ComparatorBuilder import *
from Generators.TrajectoryConnector import * 

class ContinualityConnector(ITransformer,TrajectoryConnector):

    def setSelf(self):
        ITransformer.setSelf(self)
        self.setParameters(
            PARAMETERS.tryGetParameter(self,PARAMETERS.gridSize,8),
            PARAMETERS.tryGetParameter(self,PARAMETERS.borderSize,0.05),
            PARAMETERS.tryGetParameter(self,PARAMETERS.comparators,None),
            PARAMETERS.tryGetParameter(self,PARAMETERS.classify,None),
            PARAMETERS.tryGetParameter(self,PARAMETERS.excludedArea,[]),
            PARAMETERS.tryGetParameter(self,PARAMETERS.minimalNumberOfDetections,4)
            )

    def setParameters(self,gridSize,borderSize,comparators,classify,noGoZone,minimalDetections):
        self.borders = borderSize
        self.classify = classify
        self.comparators = comparators
        self.gridSize = gridSize
        self.noGoZone = noGoZone
        self.minimalDetections = minimalDetections

    def _getFirstPoint(self,trajectory):
        try:
            shape = trajectory.cache._ContinualityConnector_firstPoint
        except:
            shape = Point(trajectory.getPoints()[0])
            trajectory.cache._ContinualityConnector_firstPoint = shape
        return shape

    def _getLastPoint(self,trajectory):
        try:
            shape = trajectory.cache._ContinualityConnector_lastPoint
        except:
            shape = Point(trajectory.getPoints()[-1])
            trajectory.cache._ContinualityConnector_lastPoint = shape
        return shape


    def _setBorders(self,perc):
        heigth = self.cache.cameraProperties.height
        width = self.cache.cameraProperties.width
        self.minX = perc * width
        self.maxX = (1-perc) * width
        self.minY = perc * heigth
        self.maxY = (1-perc) * heigth

    def _setExcludedArea(self,noGoZone):
        self.noGoAreas = []
        heigth = self.cache.cameraProperties.height
        width = self.cache.cameraProperties.width

        for area in noGoZone:
            ar = map(lambda x: (x[0]*width, x[1]*heigth),area)
            self.noGoAreas.append(Polygon(ar))
        

    def _isInExcludedZone(self,point):
        for area in self.noGoAreas :
            if(area.contains(point)):
                return True
        return False

    def _startIsOutPosition(self,traj):
        bt, bx, by = traj.getBeginPoint()
        start = (bx > self.maxX or bx < self.minX  or by > self.maxY or by < self.minY)
        return start or self._isInExcludedZone(self._getFirstPoint(traj))
    
    def _endIsOutPosition(self,traj):
        et, ex, ey = traj.getEndPoint()
        end = (ex > self.maxX or ex < self.minX  or ey > self.maxY or ey < self.minY)
        return end or self._isInExcludedZone(self._getLastPoint(traj))

    def _isOutPosition(self,tr):
        """Trajectory start and end position is out position."""
        end = self._endIsOutPosition(tr)
        start = self._startIsOutPosition(tr)
        return start and end

    def _isOutTime(self,tr):
        #Not NEEDED NOT USED NOW.
        return False

    def _removeBordersTrajectories(self,trajectories):
        return [ tr for tr in trajectories if( not self._isOutPosition(tr) and not self._isOutTime(tr)) ]
      
    #MERGE
    def _splitByGridAndTime(self,trajectorie,comparator,numberOfGridParts):
        """Split trajectories to grid and compare trajectories in cells with neighbourhood. Return compared trajectories."""
        
        #Split trajectories into grid, but one for start and one for end. 
        #Almost the same approach as in trajectoriesToDetections, but with small updates. 
        #The generic version was implemented, but time to time, to test a new ideas is better to keep separated
        numberOfGridParts = numberOfGridParts
        windowsSize = 2
        if(numberOfGridParts>windowsSize):
            nogW = numberOfGridParts
            nogH = numberOfGridParts
            height = self.cache.cameraProperties.height
            width = self.cache.cameraProperties.width
            hBound = height / nogH
            wBound = width / nogW
            startGrid = [[[] for i in range(0,nogH)]  for k in range(0,nogW)]
            endGrid = [[[] for i in range(0,nogH)]  for k in range(0,nogW)]
            #GRID CREATED
    
            #Sort trajectories to GRID
            for traj in trajectorie:
                startTime, startX, startY = traj.getBeginPoint()
                endTime, endX, endY = traj.getEndPoint()
                if(not self._startIsOutPosition(traj)):
                    startGrid[int(startX//wBound)][int(startY//hBound)].append(traj)
                
                if(not self._endIsOutPosition(traj)):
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
            error("UNEXPECTED STATE!")

    def _compareTrajectoriesTime(self,traj1,traj2,comparator):
        if(traj2.getEndTime()<traj1.getBeginTime()): #OVERIT ZE traj1 nema zacatek uz mimo hranice

            comp = self.compareTrajectories(traj1,traj2,comparator)
            if comp :
                comp.secondTime = traj1.getBeginTime() #pujdu podle casu  pri porovnavani v idealnim pripade tam pak bude malicko moznosti 
            return comp
        return None
        

    def compareTrajectories(self,traj1,traj2,comparator):
        isValid, comparison = comparator.compare(traj1,traj2)
        if(isValid):
            com = ObjectComparison(traj1,traj2,comparison, isValid)
            com.setClassification(comparator.generateClassification(com.getComparison))
            if(comparator.checkTreshold(com.getClassification)):
                return com
        return None


    def _connectTrajectoriesBasic(self,traj,compared,comparator):            
        #SORT BY TIME AND CONFIDENCE -> THE IDEA IS , THAT WE SHOULD FIRST PAIR A TRAJECTORIES AT THE BEGING, BECAUSE THEY ARE CONNACTABLE WITH LESS TRAJECTORIES
        sortedCom = sorted(compared, key = lambda comp: (comp.secondTime,1-comp.getClassification))
        detToTraj = self.connectTrajectoriesGeneric(sortedCom)        
        trajectories = [t for t in set(detToTraj.values()) if not t.isEmpty()]
        return trajectories

    def _findBestConnections(self,trajectories,comparatorTraj,gridSize):
        compared = self._splitByGridAndTime(trajectories,comparatorTraj,gridSize)
        trajectories = self._connectTrajectoriesBasic(trajectories,compared,comparatorTraj)
        trajectories = [x for x in trajectories if not x.isEmpty()] 
        [traj.buildFeatures() for traj in flatten(trajectories)]
        return trajectories

    def generate(self,groups):
        self._setBorders(self.borders)
        self._setExcludedArea(self.noGoZone)
        gridSize = self.gridSize

        #get Comparators from json 
        comparators = [COMPARATOR(c) for c in self.comparators]
        classify = CLASSIFY(self.classify)
        comparator = ComparatorBuilder(comparators,classify)
        
        groups = flatten(groups)
        groups = [x for x in groups if len(x.detections) > self.minimalDetections]
        filtered = self._removeBordersTrajectories(groups) #REMOVE TRAJECTORIES, THAT ARE GOOD ENOUGHT, Start and end in borders
        while(filtered and gridSize>2 ): #WWHILE THERE ARE TRAJECTORIES THAT SHOULD BE CONNECTED AND THE SIZE OF GRID IS BIG ENOUGHT
            filtered = self._findBestConnections(filtered,comparator,gridSize) # DO THE BEST CONNECTION      
            filtered = self._removeBordersTrajectories(filtered) #REMOVE TRAJECTORIES, THAT ARE GOOD ENOUGHT, Start and end in borders
            gridSize = int(gridSize//2)
            
        groups = [x for x in groups if not x.isEmpty()]
        
        return groups