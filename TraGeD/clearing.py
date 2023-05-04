from Common.PropertiesJSON import *
from multiprocessing import *
from Database.DBConnector import *

""""
Functions to support database operations. 
- CLEARING TEST DATA, DEBUGING INSERTED DATA
"""

def deleteModels(models):
    [deleteModel(model) for model in models]

def deleteModel(model):
    """Delete model - and all related data as trajectories."""
    query = "SELECT id FROM traj WHERE traj_model = %s" % model
    con = SingletonConnector.getInstance()
    trajectoriesToRemove = con.fetchResults(query)
    if(trajectoriesToRemove):
        trajectoriesToRemove = "(\'"+"\',\'".join([str(tr[0]) for tr in trajectoriesToRemove])+"\')"
        query = "DELETE FROM traj_detection WHERE traj in %s"%trajectoriesToRemove 
        con.executeQuery(query)
        query = "DELETE FROM traj_smooth WHERE traj in %s"%trajectoriesToRemove 
        con.executeQuery(query)
        query = "DELETE FROM traj WHERE id in %s"%trajectoriesToRemove 
        con.executeQuery(query)
        query = "DELETE FROM traj_model WHERE id = %s" % model
        con.executeQuery(query)

def deleteCamera(camera):
    """Delete camera and all its data - trajectories,detections, and so on."""
    query = "SELECT id FROM traj WHERE camera = %s" % camera
    con = SingletonConnector.getInstance()
    trajectoriesToRemove = con.fetchResults(query)
    if(trajectoriesToRemove):
        trajectoriesToRemove = "(\'"+"\',\'".join([str(tr[0]) for tr in trajectoriesToRemove])+"\')"
    
        #TRAJECTORIE
        query = "DELETE FROM traj_detection WHERE traj in %s"%trajectoriesToRemove 
        con.executeQuery(query)
        query = "DELETE FROM traj_smooth WHERE traj in %s"%trajectoriesToRemove 
        con.executeQuery(query)
        query = "DELETE FROM traj WHERE id in %s"%trajectoriesToRemove 
        con.executeQuery(query)
    
    #DETEKCE A FRAMY
    query = "SELECT id FROM frame WHERE camera = %s" % camera
    framesToRemove = con.fetchResults(query)
    if(framesToRemove):
        framesToRemove = "(\'"+"\',\'".join([str(tr[0]) for tr in framesToRemove])+"\')"
        query = "DELETE FROM detection WHERE frame in %s"%framesToRemove
        con.executeQuery(query)
        query = "DELETE FROM frame WHERE camera = %s" % camera
        con.executeQuery(query)

    #CAMERA
    query = "DELETE FROM camera WHERE id = %s" % camera
    con.executeQuery(query)

def getModel(id):
    query = "SELECT * FROM traj_model WHERE id = %s" % id
    con = SingletonConnector.getInstance()
    OUTPUT = con.fetchResults(query)[0][2]
    formatted_output = OUTPUT.replace('\\n', '\n').replace('\\t', '\t')
    print(formatted_output)


def displayMultipleUsedDetectionInAnnotation(camera):
    connector = SingletonConnector.getInstance()
    query = """
    SELECT 
    I.DETECTION, D.TRAJECTORY
    FROM 
        (SELECT DETECTION, COUNT(D.TRAJECTORY) TRAJS FROM ANNOTATED_DETECTION D JOIN ANNOTATED_TRAJECTORY T ON D.TRAJECTORY=T.ID  WHERE camera = %s GROUP BY DETECTION) I
    JOIN ANNOTATED_DETECTION D ON I.DETECTION=D.DETECTION
        WHERE I.TRAJS >= 2
    ORDER BY I.DETECTION,D.TRAJECTORY
    """%camera
    results = connector.fetchResults(query)
    if(results):
        print("DETECTION - TRAJECTORY")
        for fetched in results:
            print(str(fetched[0])+" - "+str(fetched[1]))
    else:
        print("THERE IS NO MULTIPLY ANNOTATED DETECTION")


"""
This is a place to write scripts to delete/verify data.
This is place determined to doone-time things, that are eazier to do in python short scripts than SQL. (Even thought it is not as fast as it could be written in SQL.)   
"""
#displayMultipleUsedDetectionInAnnotation(921)
#deleteCamera(953)
#[deleteCamera(i) for i in range(944,948)]
getModel(2198)
#i = [deleteCamera(c) for c in [926,927]]
#deleteModels([c for c in range(1450,1790)])
#deleteModels([541,540,542,535,536,537,538,532,543,544,523,524,525,526,528,529,530,531,532,534])
#displayMultipleUsedDetectionInAnnotation(916)
#getModel(2208)