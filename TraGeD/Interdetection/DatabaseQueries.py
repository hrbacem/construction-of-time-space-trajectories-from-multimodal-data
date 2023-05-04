from Database.DBConnector  import * 
from Structures.DB_Structures import *
from Interdetection.Structures import *

def getCameraMetaData(camera=40):
    query = """
    SELECT fps,w,h
    FROM camera
    WHERE id = %s;
    """%(camera) 

    connector = SingletonConnector.getInstance()
    results = connector.fetchResults(query)
    if(results):
        data = results[0]
        fps,width,height = data[0],data[1],data[2] 
        return fps,width,height
    else:
        print("fail")
        return {}

def getFramesMeteData(camera=40):
    query = """
    SELECT f.id, f.timestamp as timestamp
    FROM frame f
    WHERE f.camera = %s;
    """%(camera) 

    connector = SingletonConnector.getInstance()
    results = connector.fetchResults(query)
    if(results):
        meta_frames = {fetched[0]:fetched[1] for fetched in results}    
        return meta_frames
    else:
        print("fail")
        return {}

def getCurrentGeneration(table,camera=40,model=2198):
    query = 'SELECT COALESCE(MAX(GENERATION),0) FROM %s WHERE CAMERA = %s AND  MODEL = %s;'%(table,camera,model)
    connector = SingletonConnector.getInstance()
    result = connector.fetchResults(query)
    if(result):
        return result[0][0]+1 #GET LATES +1 -> 0 IS NEVER USED
    else:
        print("Result of generation: "+str(result))
        return []
    
def storeCurrentGeneration(table,camera,model,generation):
    query = """
    INSERT INTO %s (MODEL, CAMERA, GENERATION)
    VALUES (%s, %s, %s);"""%(table,model,camera,generation)
    connector = SingletonConnector.getInstance()
    connector.executeQuery(query)
      

#Load trajectories for testing
def getTrajectories(camera=40,model=2198,limit = None):
    query = """
    SELECT t.id as trajectory, f.timestamp as timestamp,d.* FROM detection d
    JOIN traj_detection td 
    ON td.detection = d.id 
    JOIN traj t 
    ON t.id = td.traj
    JOIN frame f 
    ON d.frame = f.id
    WHERE t.camera = %s and t.traj_model = %s
    """%(camera,model) #FOR NOW  LIMIT 
    if limit :
        query+= "and t.id = %s"%limit
    connector = SingletonConnector.getInstance()
    results = connector.fetchResults(query)
    if(results):
        trajectories = {}
        for det in results:
            dets = list(det)
            traj = dets.pop(0)
            timestamp = dets.pop(0)
            if(traj not in trajectories):
                trajectories[traj] = []
            detection = Detection(dets)
            detection.setSource("DETECTION")
            detection.timestamp = timestamp
            trajectories[traj].append(detection)
        for trajKey,trajList in trajectories.items():
            trajectories[trajKey] = sorted(trajList,key= lambda d: d.frame)

        return trajectories
    else:
        print("fail")
        return []
    
def getInterdetectionTrajectories(camera=40,model=2198,limit = None):
    query = """
    SELECT t.id as trajectory, f.timestamp as timestamp,
    d.* FROM INTERDETECTION d
    JOIN traj t 
    ON t.id = d.trajectory
    JOIN frame f 
    ON d.frame = f.id
    WHERE t.camera = %s and t.traj_model = %s
    """%(camera,model) #FOR NOW  LIMIT 
    if limit :
        query+= "and t.id = %s"%limit
    connector = SingletonConnector.getInstance()
    results = connector.fetchResults(query)
    if(results):
        trajectories = {}
        for det in results:
            dets = list(det)
            traj = dets.pop(0)
            timestamp = dets.pop(0)
            if(traj not in trajectories):
                trajectories[traj] = []
            detection = Detection.constructFromInterdetection(dets)
            detection.setSource("INTERDETECTIONION")
            detection.timestamp = timestamp
            trajectories[traj].append(detection)
        for trajKey,trajList in trajectories.items():
            trajectories[trajKey] = sorted(trajList,key= lambda d: d.frame)

        return trajectories
    else:
        print("fail - No interdetection generated yet")
        return []
    
def getEnrichedTrajectories(camera=40,model=2198,limit = None):
    enriched = getInterdetectionTrajectories(camera=camera,model=model,limit=limit)
    #return enriched
    
    basic = getTrajectories(camera=camera,model=model,limit=limit)
    #return basic
    for basic_traj, basic_dets in basic.items():
        if(basic_traj in enriched):
            enriched_dets = enriched[basic_traj]
            basic_dets.extend(enriched_dets)
        basic[basic_traj] = sorted(basic_dets,key= lambda d: d.frame)
    return basic

def getUnUsedDetectios(camera=40,model=2198,class_type='PERSON'):
    query = """
    SELECT f.timestamp as timestamp, d.*
    FROM detection d
    JOIN frame f 
    ON d.frame = f.id
    WHERE f.camera = %s
    AND CLASS = \'%s\'
    AND d.ID NOT IN
    (
        SELECT d.ID
            FROM detection d
            JOIN traj_detection td 
            ON td.detection = d.id 
            JOIN traj t 
            ON t.id = td.traj
            WHERE t.camera = %s and t.traj_model = %s
    )
    """%(camera,class_type,camera,model) #FOR NOW  LIMIT 

    connector = SingletonConnector.getInstance()
    results = connector.fetchResults(query)
    if(results):
        detections = []
        for det in results:
            dets = list(det)
            timestamp = dets.pop(0)
            detection = Detection(dets)
            detection.timestamp = timestamp
            detections.append(detection)           
        return detections
    else:
        print("fail")
        return []
