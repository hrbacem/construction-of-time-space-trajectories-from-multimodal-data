import argparse
from Database.DBConnector  import * 
from Structures.DB_Structures import *
from Anotation.Paint import *               

def argumentParser():
    parser = argparse.ArgumentParser()
    parser.add_argument("--camera","-c",help = "Id of camera in database.",type=int,required=True)
    parser.add_argument("--interdetections","-i",help = "Display interdetections.",type=bool,required=False,default=False)
    return parser.parse_args()

if __name__ == '__main__':
    
    args = argumentParser()
    camera = args.camera
    interdetections = args.interdetections 
    Anotations(camera,interdetections)