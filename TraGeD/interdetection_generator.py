from Interdetection.Structures import *
from Interdetection.Enrichers import *
from Interdetection.Interpolations import *
from Interdetection.DatabaseQueries import *
import argparse
from Common.Functions import *
from Interdetection.InterdetectionInVideo import *
def argumentParser():
    parser = argparse.ArgumentParser()
    
    def_camera = 43
    def_traj_model = 2259
    def_video = 'F:\\VIDEOLYTICS\\NOAUDIO\\namesti.mp4'
    def_name = "namesti"
    
    def_camera = 920
    def_traj_model = 2259
    def_video = 'F:\\VIDEOLYTICS\\NOAUDIO\\MATEJ\\rvacka_pravo.mp4'
    def_name = "rvacka_pravo"
    
    #def_camera = 48
    #def_traj_model = 2259
    #def_video = 'F:\\VIDEOLYTICS\\NOAUDIO\\namesti2.mp4'
    #def_name = "namesti2"
    
    def_camera = 40
    def_traj_model = 2198
    def_video = 'F:\\VIDEOLYTICS\\NOAUDIO\\duke.mp4'
    def_name = "duke"
    
    parser.add_argument("--camera","-c",help = "",default = def_camera,type=str,required=False)
    parser.add_argument("--model","-m",help = "",default = def_traj_model,type=str,required=False)
    parser.add_argument("--name","-n",help = "",default = def_name,type=str,required=False)
    parser.add_argument("--video","-v",help = "",default = def_video,type=str,required=False)
    parser.add_argument("--outputLevel","-o",help = "Output level: [DEBUG;INFO;WARNING;ERROR;CRITICAL].",type=str,default = None,required=False)
    parser.add_argument("--local","-l",help = "Create local vizualization.",type=str,default = False,required=False)
    parser.add_argument("--database","-d",help = "Store to the databaze.",type=str,default = False,required=False)
    parser.add_argument("--trajectory","-t",help = "Run for concreat trajectory.",type=str,default = False,required=False)
    return parser.parse_args()

def runInterdetectionGeneration(camera, traj_model, name, video,trajectory, outputLevel, local_store, db_store):
    setLogingLevel(outputLevel)
    logging.info("Load data from the database.")
    json_file = name+".json"
    video_file = name+"_video.mp4"
    
    trajectories = getTrajectories(camera,traj_model,trajectory) 
    logging.info("Trajectories loaded from database.")
    meta_frames = getFramesMeteData(camera)
    fp,width,height = getCameraMetaData(camera)
    frames_offset = min(meta_frames)
    logging.info("Camera data loaded from database.")
    unMatchedDetections = getUnUsedDetectios(camera,traj_model)
    fillMissingDetectioGenerator = FillMissingDetectioGenerator(meta_frames)
    
    connector = DetectionConnector()
    
    collector = TrajectoryCollector()
    
    # THINKS THAT HAS TO BE DONE FOR EACH TRAJECTORY AND ARE TOTALY SEPARATED - interpolation ha to be done individually
    for key,value in trajectories.items():   
        trajectory = ExtendedTrajectory(key,value)
        fillMissingDetectioGenerator.generateDetections(trajectory)
        trajectory.makeFrameOffset(frames_offset)
        collector.addExtededTrajectory(trajectory)
        
    
    # COMMON - walk throught video - can be common
    #MAKE CROP FOR DB
    loadInterdetectionsCrops(collector.getInterdetection(),video)
    
    #There is ann possibility, that the trajectories are not 100% thus, we need to try find existing detections and connect them newly generated
    connect_unmatched = connector.connectDetections(collector.getInterdetection(),unMatchedDetections)
    
    # connect un assigned detections to the trajectory
    connector.addUnmatchedToTrajectories(connect_unmatched)
    
    #collector.displayGeneratedInterdetections()
    if(local_store):
        collector.storeToJson(json_file) 
        backGenerateVideo(json_file,video,video_file)
    
    if(db_store):
        generation = getCurrentGeneration('INTERDETECTION_GENERATION',camera,traj_model)
        storeCurrentGeneration('INTERDETECTION_GENERATION',camera,traj_model,generation)
        collector.storeGeneratedDetectionsWork(generation)
        collector.storeMatchedDetections()
    

if __name__ == '__main__':
    args = argumentParser()
    camera = args.camera
    traj_model = args.model
    name =args.name
    video = args.video
    outputLevel = args.outputLevel
    local_store = args.local
    db_store = args.database
    trajectory = args.trajectory
    runInterdetectionGeneration(camera, traj_model, name, video, trajectory, outputLevel, local_store, db_store)
    
