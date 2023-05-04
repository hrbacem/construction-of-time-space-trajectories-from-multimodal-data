from Database.DBConnector  import * 
from Structures.DB_Structures import *
from Common.Functions  import * 

from Descriptors.Structures import *
from Descriptors.BlockGenerators import *
from Descriptors.FeaturesGenerators import *
import argparse

#Load trajectories for testing
from Interdetection.DatabaseQueries import getEnrichedTrajectories,getCurrentGeneration,storeCurrentGeneration

def runDescriptorGenerator(camera, traj_model, image, outputLevel, vizual, db_store,traj_limit_size=200):
    trajectories = getEnrichedTrajectories(camera,traj_model)
    
    speed_feature = SpeedSizedFeature()
    direction_feature = DirectionFeature()
    
    if db_store:
        generation = getCurrentGeneration('DESCRIPTOR_GENERATION',camera,traj_model)
        storeCurrentGeneration('DESCRIPTOR_GENERATION',camera,traj_model,generation)
    
    for key,value in trajectories.items():   
        if len(value)<=traj_limit_size:
            continue
        semantic = SemanticTrajectory(key,value,FixSizeBlocks(60))
        
        # GENERATE THE FEATURES FOR BLOCKS
        semantic.generate(speed_feature)
        semantic.generate(direction_feature)
                         
        # MERGE BLOCKS BY ITS CLASSIFICATION                          
        direction_feature.makeSubBlocks(semantic)
        speed_feature.makeSubBlocks(semantic)
        
        #DISPLAY RESULTS
        if vizual:
            print(vizual)
            visualization = Visualization(image)
            semantic.visualizeTrajectoryMapping(visualization)
            pass
        #Currently we are not inserting results into DB, cause we are mainly focused on the data debuging to reache the best posiible outcome - SIZE OF BLOCK AND SO ON
        #STORE TO THE DATABASE
        if db_store:
            semantic.storeToDatabase(generation,camera,traj_model)

    
    
def argumentParser():
    parser = argparse.ArgumentParser()
    def_camera = 40
    def_traj_model = 2198
    def_image = "Descriptors/images/duke.png"
    parser.add_argument("--camera","-c",help = "Camera whose trajectories load",default = def_camera,type=str,required=False)
    parser.add_argument("--model","-m",help = "Model used to generate trajectories",default = def_traj_model,type=str,required=False)
    parser.add_argument("--image","-i",help = "Reference image of the video.",default = def_image,type=str,required=False)
    parser.add_argument("--outputLevel","-o",help = "Output level: [DEBUG;INFO;WARNING;ERROR;CRITICAL].",type=str,default = None,required=False)
    parser.add_argument("--vizual","-v",help = "Create local vizualization.",type=bool,default = False,required=False)
    parser.add_argument("--database","-d",help = "Store to the databaze.",type=bool,default = False,required=False)
    parser.add_argument("--limit","-l",help = "The minimal number of detection in trajectory to display",default = 200,type=int,required=False)

    return parser.parse_args()


if __name__ == '__main__':       
    args = argumentParser()
    camera = args.camera
    traj_model = args.model
    image =args.image
    outputLevel = args.outputLevel
    vizual = args.vizual
    db_store = args.database
    traj_limit_size = args.limit
    runDescriptorGenerator(camera, traj_model, image, outputLevel, vizual, db_store,traj_limit_size)
        
        
        