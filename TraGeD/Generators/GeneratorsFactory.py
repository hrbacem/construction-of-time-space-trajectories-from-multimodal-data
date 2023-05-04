from Common.PropertiesJSON import *
from Common.Functions import *
from Database.DBConnector import *
from Structures.DB_Structures import *
from Structures.ObjectComparison import *
from Generators.DetectionsToTrajectories import *  
from Generators.TrajectoriesToTrajectories import *  
from Generators.LoaderFromDatabase import * 
from Generators.TrajectoryTransformer import * 
from Generators.TrajectoryGetter import *  

 
def bindex(list_,minimum):
    frm = 0
    to = len(list_)
    while frm < to:
        mid = (frm+to)>>1
        if list_[mid].getBeginTime() >= minimum :
            to = mid
        else:
            frm = mid+1
    return frm

def transform(trajectorie,size):
    """Split trajectories to the chunks, by time. Try to connect end to start."""
    #This function is in the current version deprecated(UNUSED)
    #The idea was, to take N trajectories ending in time <=X, and put then into one chunk with N Trajectories starting in time >X 
    #This was one of the test/approaches, but is no more use, because use grid is  way more efficient
    start_sort = sorted(trajectorie, key=lambda x: (x.getBeginTime(),x.getEndTime()))
    end_sort = sorted(trajectorie, key=lambda x: (x.getEndTime(), x.getBeginTime()))
    half = int(size/2)
    epsilon = + datetime.timedelta(milliseconds=1)
    chunks =[]
    while(len(start_sort)>2*half):
        pre =[end_sort.pop(0) for i in range(1,half)]
        [start_sort.remove(v) for v in pre]
        minimum = pre[0].getEndTime()+epsilon
        index = bindex(start_sort,minimum)
        if(index+half>=len(start_sort)):
            index=len(start_sort)-half
        post = [start_sort.pop(index) for i in range(1,half)]
        [end_sort.remove(v) for v in post]
        chunks.append(pre + post)
    chunks.append(start_sort)
    return chunks

class GeneratorsFactory:

    def __init__(self):
        self.operations = {
            DETECTIONS.getname():DetectionsToTrajectories,
            TRAJECTORIES.getname():TrajectoriesToTrajectories,
            LOADING.getname():LoaderFromDatabase,
            GENERATING.getname():TrajectoryTransformer,
            REUSING.getname():TrajectoryGetter
        } 

    def generateTrajectories(self,config,cache): #ALWAYS RETURN ALIST OF TRAJECTORIES
        """Create a generator by configuration and generate a trajectories."""
        #Find a corespondig generator
        supportedOperation = None
        for val in self.operations:
            if(val in config):
                supportedOperation = val
                break
        
        ## CONFIG CONTAINS UNSUPPORTED OPERATION
        if( supportedOperation == None):
            timePrint("STARTED - ENDED: UNSUPPORTED OPERATION")        
            return []
        numb = randomInt(1,1000)
        ts = timePrint("STARTED: "+supportedOperation+"#("+str(numb)+")")
        
        
        result = []       
        operation = self.operations[supportedOperation](config[supportedOperation],self)
        result = operation.generateGroups(config[supportedOperation],cache)

        ts = timePrint("ENDED: "+supportedOperation+"#("+str(numb)+")",ts)
        return result
