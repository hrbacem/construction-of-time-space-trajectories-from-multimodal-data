#GET DATA FROM THE DB AND CREATE A MOT FORMAT
from Structures.DB_Structures import *
from Database.Inserter import *  
from Generators.GeneratorsFactory import *
from Common.Functions import *
import os
import cv2 



def loadVideo(video):
    cam = BasicQuery().getSingleCamera(video)
    if(not cam):
        error("No camera found "+str(video))
    cam.loadFramesAndDetectionsWithNoImgs(-1,0,-1,["PERSON"])
    frames = cam.frames
    return frames

def writeToFile(frames,file):
    fileWriter = open(file, "a")
    for f in frames:
        for d in f.detections:
            #format: <frame>, <id>, <bb_left>, <bb_top>, <bb_width>, <bb_height>, <conf>, <x>, <y>, <z>
            frame = d.getRefFrame().sequence_number+1
            id = d.id
            bb_left =d.left
            bb_top = d.top
            bb_width = d.width
            bb_height = d.height
            conf = d.conf
            x = -1
            y = -1
            z = -1
            fileWriter.write("%s,%s,%s,%s,%s,%s,%s,%s,%s,%s\n"%(frame,id,bb_left,bb_top,bb_width,bb_height,conf,x,y,z))
    fileWriter.close()
      
def loadAnnotatedTrajectories(camera,frames):
    detections =  {d.id:d for f in frames for d in f.detections}
    query = """
    SELECT TRAJECTORY, DETECTION 
    FROM ANNOTATED_DETECTION
    WHERE TRAJECTORY IN (
        SELECT id 
        FROM ANNOTATED_TRAJECTORY 
        WHERE %s = CAMERA
    )"""%camera
    
    connector = SingletonConnector.getInstance()
    results = connector.fetchResults(query)
    if(results):
        trajectories = {}
        for dt in results:
            traj = dt[0]
            det = dt[1]
            if not traj in trajectories:
                trajectories[traj] = []
            trajectories[traj].append(detections[det])
    return trajectories            

def loadGeneratedTrajectories(camera,model,frames):
    detections =  {d.id:d for f in frames for d in f.detections}
    query = """
    SELECT traj,detection
FROM traj_detection
WHERE traj 
    IN(
    SELECT DISTINCT(traj)
    FROM traj_detection
    where detection in 
    (
    SELECT detection
        FROM annotated_detection
        WHERE TRAJECTORY IN (
            SELECT id 
            FROM annotated_trajectory
            WHERE %s = CAMERA
            )
        )
    )
    AND traj IN (
        SELECT id 
        FROM TRAJ
        WHERE %s = CAMERA AND TRAJ_MODEL = %s
    )
    """%(camera,camera,model)
    
    connector = SingletonConnector.getInstance()
    results = connector.fetchResults(query)
    trajectories = {}
    if(results):
        for dt in results:
            traj = dt[0]
            det = dt[1]
            if not traj in trajectories:
                trajectories[traj] = []
            trajectories[traj].append(detections[det])
    else:
        print("FAILED")
        print(results)
    print(len(trajectories))
    return trajectories        
 
def writeGTToFile(frames,file,camera):
    fileWriter = open(file, "a")
    trajectories = loadAnnotatedTrajectories(camera,frames)
    
    for t in trajectories:
        for d in trajectories[t]:
            #format: <frame>,  <trajectory>, <id>, <bb_left>, <bb_top>, <bb_width>, <bb_height>, <conf>, <x>, <y>, <z>
            frame = d.getRefFrame().sequence_number+1
            id = d.id
            bb_left =d.left
            bb_top = d.top
            bb_width = d.width
            bb_height = d.height
            conf = d.conf
            x = -1
            y = -1
            z = -1
            fileWriter.write("%s,%s,%s,%s,%s,%s,%s,%s,%s,%s\n"%(frame,t,bb_left,bb_top,bb_width,bb_height,conf,x,y,z))
    fileWriter.close()     
    
def writeGeneratedToFile(frames,file,camera,model):
    fileWriter = open(file, "a")
    trajectories = loadGeneratedTrajectories(camera,model,frames)
    
    for t in trajectories:
        for d in trajectories[t]:
            #format: <frame>,  <trajectory>, <id>, <bb_left>, <bb_top>, <bb_width>, <bb_height>, <conf>, <x>, <y>, <z>
            frame = d.getRefFrame().sequence_number+1
            id = d.id
            bb_left =d.left
            bb_top = d.top
            bb_width = d.width
            bb_height = d.height
            conf = d.conf
            x = -1
            y = -1
            z = -1
            fileWriter.write("%s,%s,%s,%s,%s,%s,%s,%s,%s,%s\n"%(frame,t,bb_left,bb_top,bb_width,bb_height,conf,x,y,z))
    fileWriter.close()  
      
def makeImgs(file,target):
    vidcap = cv2.VideoCapture(file)
    success,image = vidcap.read()
    count = 1
    while success:
        cv2.imwrite(target+"/%s.jpg" % format(count, '06d'), image)     # save frame as JPEG file      
        success,image = vidcap.read()
        count += 1      
 
target_folder = "Evaluation/"
            
def downloadVideaAsMOT(video,video_file,name):
    print(str(video)+" GENERATED "+str(video_file))
    print("LOADING")
    frames = loadVideo(video)
    folder=target_folder + "MEASURED_DATA/GT_DATA/"
    path = folder+name
    os.mkdir(path)
    path_detections = path+"/det"
    os.mkdir(path_detections) #SPACE FOR DETECTIONS
    target = path+"/img1"
    os.mkdir(target) #SPACE FOR FRAMES
    
    file = path_detections+"/det.txt"
    print("WRITING - DETECTIONS")
    writeToFile(frames,file)

    #THIS IS FOR CASES< WHERE THE VIDEO HAS TO BE IN IMG-FRAME - FOR MOT challenge
    #makeImgs(video_file,target)
    
    path_trajectories = path+"/gt"
    os.mkdir(path_trajectories) #SPACE FOR DETECTIONS
    file = path_trajectories+"/gt.txt"
    print("WRITING - GT")
    writeGTToFile(frames,file,video)
    
def downloadGeneratedAsMOT(video,model):
    print(str(video)+" GENERATED "+str(model))
    print("RESULTS ONLY")
    print("LOADING")
    frames = loadVideo(video)
    file = target_folder + "MEASURED_DATA/TRAGED/"+str(video)+"_"+str(model)+".txt"
    print("WRITING")
    writeGeneratedToFile(frames,file,video,model)
    

    




