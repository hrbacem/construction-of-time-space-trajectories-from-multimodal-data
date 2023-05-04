from Generators.IGroupsGenerators import * 
from Common.PropertiesJSON import REUSING
from Common.Functions import *

class TrajectoryGetter(IGroupsGenerator):

    def __init__(self,config,builder):
        IGroupsGenerator.__init__(self,config,builder)
        self.params = REUSING(config)

    def getLabel(self):
        return "Get trajectories."

    def _connectByDetections(self,trajectories):
        """Take trajectories, and connect those, containing same detection."""
        #This code is almost the same as in DetectionsToTrajectories BUT, there we are having a different objects! and also the logic is slightly different
        #In this approach, we can tolerate, that a detection is in two trajectories, that are not mergable,
        #because: 1) we will remove detection from one of the trajectries
        #2) Trajectories was created in two different runs
        
        #Create map detections to trajectories
        mapping = {}
        for chunk in trajectories:
            for trajectory in chunk:
                for detection in trajectory.detections:
                    if(detection.id not in mapping):
                        mapping[detection.id] = []
                        mapping[detection.id].append((trajectory,chunk))
                    else:
                        mapping[detection.id].append((trajectory,chunk))
                
        logging.info("CONNECTING OF: %s Trajectories"%(len(mapping)))
        connected = 0
        index = 0
        removedDetections = 0
        #Take detections with multiple trajectories and connect themt those trajectories if possible
        for con in mapping:
            trajs =  mapping[con]
            size = len(trajs)
            if(size>1):
                mid = size//2
                main = trajs[mid][0]
                for t in trajs :
                    traj = t[0]
                    chnk = t[1]
                    if(main != traj):
                        traj.removeDetectionById(con)
                        if(main.areGroupsMergable(traj)):
                            connected += 1
                            if(traj in chnk):
                                chnk.remove(traj)
                            main.absorbGroup(traj)
                        else:
                            removedDetections +=1

        logging.info("CONNECTED : %s Trajectories"%(connected))
        logging.info("REMOVED DUPLICATES : %s Detections"%(removedDetections))
        return trajectories

    def generateGroups(self,conf,cache):
        trajectories = cache.trajectories
        if(trajectories==None):
            error("There has to be defined trajectories!")
        chunkS = self.params.sizeOfChunk
        if(chunkS > 1):
            trajectories = split(trajectories,chunkS) 
        self._connectByDetections(trajectories)
        return trajectories

