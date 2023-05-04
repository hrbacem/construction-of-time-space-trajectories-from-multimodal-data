
class TrajectoryConnector:   
    def connectTrajectoriesGeneric(self,sortedCompared):
        """Connect trajectories. Pop comparison with highestconfidence and try to connect them."""
        #Pop out trajectories with highest confidence and try to merge them
        detToTraj = {}
        while(sortedCompared):
            comp = sortedCompared.pop(0)
            d1, d2 = comp.getDet1, comp.getDet2
            if(d1.id < d2.id ):
                d1, d2 = d2, d1 
            traj1 = detToTraj.get(d1,d1)
            traj2 = d2
            if(traj1.areGroupsMergable(traj2)):
                detToTraj[d1] = traj1 
                detToTraj[d2] = traj1  
                traj1.absorbGroup(traj2)
        return detToTraj