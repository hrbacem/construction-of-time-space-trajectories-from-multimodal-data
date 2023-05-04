import json
import sys
import argparse

from Structures.DB_Structures import *
from Database.Inserter import *  
from Generators.GeneratorsFactory import *
from Common.Functions import *

class dataSource(object):
    def loadDetections(self):
        pass

class database_dataSource(object):
    pass
    
class file_dataSource(object):
    pass

class TragedRunner:
    
    def __init__(self, camera , file_name = None, model = None):
        if(file_name == None and model == None):
            error("Missing required arguments!")
        config = None
        inserter = None 
        self.camera = camera
        if(model is not None):
            logging.info("Load model from database.")
            inserter = Inserter(camera,model) #COMMENTED FOR PRESENTATION
            data = inserter.get_options()
            config = json.loads(data)
        else:
            logging.info("Create a new model in database.")
            with open(file_name, 'r') as file:
                data = file.read()
                config = json.loads(data)
            metadata = METADATA(config)
            inserter = Inserter(camera, None, metadata.description, metadata.generator, data, False) #COMMENTED FOR PRESENTATION
        self.inserter = inserter 
        self.config = config

    def run(self):
        """Run generating of the trajectories by configuration."""
        inserter = self.inserter
        config = self.config
        framesSetting = FRAMES(config)
        camera = self.camera
        ts = timePrint("START OF GENERATING TRAJECTORIES")    
        if(framesSetting.loadAndMerge is None):
            #LOAD ALL DATA ALL IN ONCE
            cameraProperties = self._loadDetections(camera,framesSetting)
            trajectories = self._startGenerating(config,cameraProperties)    
            inserter.storeTrajectories(trajectories)
        else:
            #LOAD DATA BY CHUNKS AND CONNECT IT
            plan = self._generatePlan(camera,framesSetting)
            latest = []
            size = framesSetting.loadAndMerge.concatSize
            mergableConfig = framesSetting.loadAndMerge.connector
            for chunk in plan: 
                #LOAD A CHUNG OF DATA
                cameraProperties = self._loadDetections(camera,framesSetting,chunk)
                trajectories = self._startGenerating(config,cameraProperties)
                latest.append(trajectories)
                
                #IF WE HAVE ENOUGH DATA, TRY TO CONNECT TRAJECTORIES
                if(len(latest)>=size):
                    self._startGenerating(mergableConfig ,cameraProperties,[flatten(latest)]) #result is irelevant -> data are stored in chunks(latest)
                    latest = [[x for x in traje if not x.isEmpty()] for traje in latest]
                    last = latest.pop(0)
                    inserter.storeTrajectories(last)
            
            #CONNECT REST OF ALL TRAJECTORIES
            if(latest):
                self._startGenerating(mergableConfig ,cameraProperties,[flatten(latest)]) #result is irelevant -> data are stored in chunks(latest)
                latest = [[x for x in traje if not x.isEmpty()] for traje in latest]
                for last in latest:
                    inserter.storeTrajectories(last)      
                    
        ts = timePrint("END OF GENERATING DETECTIONS. Camera: %d Model: %d"%(camera,inserter.get_model_id()),ts) 
        return inserter.get_model_id()

    def _generatePlan(self,camera,framesSetting):  
        """Create a plan how to load data by chunks from the database."""
        #LOAD NUMBER OF THE FRAMES FOR CAMERA         
        query = """SELECT COUNT(*) FROM frame WHERE camera = %d"""%(camera)
        con = SingletonConnector.getInstance()
        data = con.fetchResults(query)

        if(data == None or data[0] == None or data[0][0] == None):
            raise "INVALID CAMERA!"
        s = data[0][0]
        nfs = framesSetting.numberOfFrames 
        
        #if numberOfFrames is -1, we can load all frames at once
        if(nfs < 0):
            nfs = s
        size = min(data[0][0],nfs)
        maxLoad = framesSetting.loadAndMerge.maximalNumberOfFramesToLoad
        overlap = framesSetting.loadAndMerge.overlap
        if(maxLoad == None):
            #we can load all frames at once
            return [[0,size,None]]

        #split the frames into a chunks and generate a plan to load it
        chunks = math.ceil(size/(maxLoad-overlap))
        chnks = []
        chnks.append([0,maxLoad,None])
        for i in range(1,chunks):
            chnks.append([i*(maxLoad-overlap),maxLoad,None])
        return chnks
          
    def _loadDetections(self,camera,framesSetting,chunk=[]):
        ts = timePrint("STARTED :"+"FRAMES LOADING!")

        cam = BasicQuery().getSingleCamera(camera)
        if(not cam):
            error("No camera found "+str(camera))
        #LOAD FRAMES, with limits, use configuration
        frames = framesSetting.numberOfFrames 
        skip = framesSetting.skipOfFrames
        perSecond = framesSetting.framesPerSecond
        classes = framesSetting.supportedClasses
        
        #If we have a specified chunk to load, we have to override properties.
        if(chunk!=[]):
            skip = chunk[0]
            frames = chunk[1]
            if(chunk[2]!=None):
                perSecond = chunk[2]
        cam.loadFramesAndDetections(frames,skip,perSecond,classes)
        frames = cam.frames

        ts = timePrint("ENDED :"+"FRAMES LOADING!",ts)
        logging.info("LOADED FRAMES FOR: "+str(camera)+" COUNT: "+str(len(frames)))
        return cam
    
    def _startGenerating(self,config,cameraProperties,trajectories = None):
        #CREATE CACHE OBJECT, SET DATA AND RUN THE GENERATION
        cache = Cache()
        cache.frames = cameraProperties.frames
        cache.cameraProperties = cameraProperties
        cache.trajectories = trajectories 
        trajs = GeneratorsFactory().generateTrajectories(config,cache)
        return flatten(trajs)

def argumentParser():
    parser = argparse.ArgumentParser()
    parser.add_argument("--camera","-c",help = "Id of the camera in database.",type=int,required=True)
    parser.add_argument("--model","-m",help = "Id of the model to use as configuration.",default = None,type=int,required=False)
    parser.add_argument("--config","-s",help = "File with configuration for traged.",default = None,type=str,required=False)
    parser.add_argument("--outputLevel","-o",help = "Output level: [DEBUG;INFO;WARNING;ERROR;CRITICAL].",type=str,default = None,required=False)
    return parser.parse_args()

if __name__ == '__main__':    

    args = argumentParser()
    camera = args.camera
    fil_name = args.config
    model = args.model
    outputLevel = args.outputLevel
    setLogingLevel(outputLevel)
    
    if(len(sys.argv)<3):
        print("MISSING ARGUMENTS")
        exit(1)
    
    tragedrunner = TragedRunner(camera=camera,model = model,file_name = fil_name)
    model_id = tragedrunner.run()
    logging.info(sys.argv)

        

    
