from Structures.DB_Structures import *
from Comparators.IComparator import *

import numpy as np
from Common.PropertiesJSON import *
class HistogramComparatorForDetections(IComparator):
    """Compare histograms of two detections. Can compare subpart of imgs. """
    def compareHistograms(self,h1,h2,min=0):
        #this method was used in the original implementation       
        corr = np.corrcoef(h1, h2)[0, 1]
        # linear mapping interval [min, 1] to interval [0, 1]
        return np.interp(corr, [min, 1], [0, 1])

    def compareImgs(self, img1,img2,minV,perc = None,percList = None):
        if(percList == None):
            im1 = self.cropImg(img1,perc)
            h1 = im1.histogram()
            
            im2 = self.cropImg(img2,perc)
            h2 = im2.histogram()      
            return self.compareHistograms(h1,h2,minV)
        else:
            maxValue = 0

            for percenta in percList:
                im1 = self.cropImg(img1,percenta)
                h1 = im1.histogram()
             
                im2 = self.cropImg(img2,percenta)
                h2 = im2.histogram()      
                val = self.compareHistograms(h1,h2,minV)
                if(val == 0):
                    return 0
                maxValue = max(maxValue,val)
            return maxValue
            
    def setSelf(self):
        IComparator.setSelf(self)
        self.setParameters(
            PARAMETERS.tryGetParameter(self,PARAMETERS.crop,0),
            PARAMETERS.tryGetParameter(self,PARAMETERS.minValueForHistogram,0),
            PARAMETERS.tryGetParameter(self,PARAMETERS.cropList,None),
            PARAMETERS.tryGetParameter(self,PARAMETERS.pickImgs,None),
            PARAMETERS.tryGetParameter(self,PARAMETERS.numberOfImgs,1)
        )

    def setParameters(self,percenta,minV,percList,pick,size):
        self.percenta = percenta
        self.minV = minV
        self.percList = percList
        self.pick = pick
        self.size = size


    def compare(self,det1,det2):        
        percenta = self.percenta 
        minV = self.minV 
        percList = self.percList
        return self.compareImgs(Image.fromarray(det1.image),Image.fromarray(det2.image),minV,percenta,percList)
        

    def cropImg(self,img,per):
        if(per == None and per > 0):
            return img
        width, height = img.size
        perc = per
        left = width * perc
        top = height * perc
        right = width * (1-perc)
        bottom = height * (1-perc)
        img = img.crop((left, top, right, bottom))
        return img
  
import random
class HistogramComparatorForTrajectories(HistogramComparatorForDetections):
    """Compare histograms of two trajectories. Can compare subpart of imgs. 
        Compare histograms at the place of connection - END TO START of trajectories. (OR RANDOM)
        Can compare multiple imgs. 
    """
    def random(self,traj,size):
        imgs = traj.getImages()
        if(len(imgs)<=size):
            return imgs
        retImgs = []
        while(len(retImgs)<size and len(imgs)>0):
            numb = random.randint(0,len(imgs)-1)
            retImgs.append(imgs.pop(numb))
        return retImgs

    def connect(self,traj1,traj2,size):
        bt1, bx1, by1 = traj1.getBeginPoint()
        et1, ex1, ey1 = traj1.getEndPoint()
        bt2, bx2, by2 = traj2.getBeginPoint()
        et2, ex2, ey2 = traj2.getEndPoint()

        if(bt1>=et2 or bt2 >= et1): # DLE CASU MUSI NAVAZOVAT
            if(bt1>=et2):
               return traj1.getStartImgs(size), traj2.getEndImgs(size)
            else:
                return traj1.getEndImgs(size), traj2.getStartImgs(size)
        else:
            return self.random(traj1,size) ,self.random(traj2,size) 

    
    def best(self,imgs1,imgs2,minV):
        best = 0
        imgs1h = [i1.histogram() for i1 in imgs1] 
        imgs2h = [i2.histogram() for i2 in imgs2]

        for h1 in imgs1h:
            for h2 in imgs2h:
                rms = self.compareHistograms(h1,h2,minV)
                if(rms>best):
                    best = rms
        return best
    
    def bestImg(self,imgs1,imgs2,minV,perc = None,percList = None):
        best = 0
        for h1 in imgs1:
            for h2 in imgs2:
                rms = self.compareImgs(h1,h2,minV,perc,percList)
                best =max(rms,best)
        return best

    def compare(self,traj1,traj2):
        percenta = self.percenta 
        minV = self.minV 
        percList = self.percList
        pick = self.pick
        size = self.size

        if(pick == "random"):
            imgT1 = self.random(traj1,size) 
            imgT2 = self.random(traj2,size) 
        else:
            imgT1, imgT2 = self.connect(traj1,traj2,size)
        
        rms = self.bestImg(imgT1,imgT2,minV,percenta,percList)
        return rms
    
#Extension to check middle of trajectories
class HistogramComparatorForTrajectoriesVerified(HistogramComparatorForTrajectories):
    """Compare histograms of two trajectories. Can compare subpart of imgs. 
        Compare histograms at the place of connection - END TO START of trajectories. (OR RANDOM)
        Can compare multiple imgs + compare imgs in the middle of trajectories to avoid connecting of trajectories with intersection. 
    """
    def middle(self,traj1,traj2,size):
        return traj1.getMiddleImgs(size), traj2.getMiddleImgs(size)         

    def compare(self,traj1,traj2):
        percenta = self.percenta 
        minV = self.minV 
        percList = self.percList
        pick = self.pick
        size = self.size

        if(pick == "random"):
            imgT1 = self.random(traj1,size) 
            imgT2 = self.random(traj2,size) 
        else:
            imgT1, imgT2 = self.connect(traj1,traj2,size)        
        rms = self.bestImg(imgT1,imgT2,minV,percenta,percList)
        
        imgT1, imgT2 = self.middle(traj1,traj2,size) 
        middle = self.bestImg(imgT1,imgT2,minV,percenta,percList)
        if(middle>rms):
            return rms
        else:
            return (middle+rms)/2