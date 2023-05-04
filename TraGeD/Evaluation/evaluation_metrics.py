import cv2
import numpy as np
import glob
import pandas as pd
from random import randint
from PIL import Image, ImageDraw
import argparse

#Print for duebugin -> To avoid printing durin the table generation 
def mbyprint(val):
    if(False):
        print(val)
        
mbyprint("EVALUATION:")
class Block:
    def __init__(self,data):
        self.frame = data[0]
        self.trajectory = data[1]
        self.x = data[2]
        self.y = data[3]
        self.w = data[4]
        self.h = data[5]
        self.used = False
        self.hasAssigned = None
    
    def use(self,block):
        self.used = True
        self.assignedBlock = block
        block.hasAssigned = self
            
    def isUsed(self):
        return self.used
        
    def print(self):
        print("    >"+",".join([str(key)+"-"+str(value) for key,value in self.__dict__.items()]))
    
    
    def __str__(self):
        return ("    >"+",".join([str(key)+"-"+str(value) for key,value in self.__dict__.items() if key != "hasAssigned"]))+", hasAssigned:"+str(self.hasAssigned.trajectory)
        
    def isInside(self,block):
        xpoint = block.x+(block.w/2)
        ypoint = block.y+(block.h/2)
        if(not((xpoint > self.x) and (xpoint < self.x+self.w))):
            return 0
        if(not((ypoint > self.y) and (ypoint < self.y+self.h))):
            return 0
        return 1 
        
class Trajectory:
    def __init__(self,id):
        self.id = id
        self.blocks = {}
        self.assigned = {}
        self.assigned_trajectories = set()
        self.maxFor = None
        
    def add(self,data):
        self.blocks[data[0]] = Block(data)
        
    def print(self):
        print(self.id)
        if self.assigned:
            for det in self.blocks :
                self.blocks[det].print()
                if(det in self.assigned):
                    print("\n-"+self.assigned[det].__str__())
        else:
            for det in self.blocks :
                self.blocks[det].print()
      
    def getMaxGT(self):
        All = [b.assignedBlock.trajectory for f,b in self.blocks.items() if b.isUsed() ]
        maxTrajectory = None
        if len(All)>0:
            maxTrajectory = max(set(All), key = All.count)
            return grountTrajectories[maxTrajectory]         
                
    def setMain(self):
        All = [b.trajectory for key,b in self.assigned.items()]
        self.maxTrajectory = None
        if len(All)>0:
            self.maxTrajectory = max(set(All), key = All.count)
            generatedTrajectories[self.maxTrajectory].maxFor = self

            
#Latency of the system track (LT):
# CANNOT DO IT -> BECASUSE  OF OPENCV and the way we give a first GT detection -> 0latency

def checkCoverage():
    coverage = {}
    for gkey,gvalue in grountTrajectories.items():
        if(gkey not in generatedTrajectories):
            coverage[gkey] = 0
        else:
            generated = generatedTrajectories[gkey]
            vals = []
            for g,frame in gvalue.blocks.items():
                if(g+1 in generated.blocks): 
                    ref = generated.blocks[g+1]
                    vals.append(frame.isInside(ref))
            coverage[gkey] =  sum(vals) / len(vals)
    values = [v for i,v in coverage.items()] 
    mbyprint("COVERAGE BY MYSELF(MUST MATCH IDs):"+str(sum(values) / len(values)))
    return {}
       

def coverageLocalizationHOTA_LocA():
    coverage = {}
    a_over = 0
    a_union = 0
    for gkey,gvalue in grountTrajectories.items():
        ov =0
        un = 0
        for frame,block in gvalue.blocks.items():
            if(block.hasAssigned):
                over,union = areasOfDetections(block,block.hasAssigned)
                ov += over 
                un += union
                a_over = over
                a_union = union
        loc = 0
        if(un!=0):        
            loc = ov/un
            
        coverage[gkey] = loc
    #print(coverage)
    values = [v for i,v in coverage.items()] 
    mbyprint("LocA(average per trajectory): "+str(sum(values) / len(values)))
    mbyprint("LocA: "+str(a_over/a_union))
    return {"P-LocA":(a_over/a_union)}

def checkCoverageAbsolute():
    coverage = {}
    for gkey,gvalue in grountTrajectories.items():
        coverage[gkey] = len(gvalue.assigned)/len(gvalue.blocks)
    #mbyprint(coverage)
    values = [v for i,v in coverage.items()] 
    mbyprint("AVERAGE COVERAGE: "+str(sum(values) / len(values)))
    return {"COV-AVG":(sum(values) / len(values))}

def generateAbsoluteMapping():
    sortedtrajs = sorted([t for f,t in grountTrajectories.items()], key=lambda item:min([f for f in item.blocks]))
    for gvalue in sortedtrajs:
        #GET CORRESPONDING POINTS
        currentTraj = None
        gvalue.assigned = {}
        for f,b in gvalue.blocks.items():
            if(currentTraj):
                if(f in currentTraj.blocks):
                    if(b.isInside(currentTraj.blocks[f]) and not currentTraj.blocks[f].isUsed()):
                        gvalue.assigned[f] = currentTraj.blocks[f]
                        currentTraj.blocks[f].use(b)
                        gvalue.assigned_trajectories.add(currentTraj.blocks[f].trajectory)                 
                        continue
            
            if(f not in frames):
                continue
            for refb in frames[f]:
                if(refb.trajectory == gvalue.id and b.isInside(refb) and not refb.isUsed()):
                    currentTraj = generatedTrajectories[refb.trajectory]
                    refb.use(b)
                    gvalue.assigned[f] = refb 
                    gvalue.assigned_trajectories.add(refb.trajectory)
            
            maximal = 0
            best = None
            for refb in frames[f]: 
                if(b.isInside(refb) and not refb.isUsed()):
                    common,total = areasOfDetections(refb,b)
                    val = (common/total)
                    if(val > maximal):
                        maximal = val
                        best = refb  
            if(best):
                currentTraj = generatedTrajectories[best.trajectory]
                best.use(b)
                gvalue.assigned[f] = best
                gvalue.assigned_trajectories.add(best.trajectory)
        gvalue.setMain()    

def areasOfDetections(block1,block2):
    if(block1.x>block2.x):
        b = block2
        block2 = block1
        block1 = b 
    ab1 = block1.w*block1.h
    ab2 = block2.w*block2.h
    
    #get the left area 
    top = max(block1.y,block2.y)
    bottom = min(block1.y+block1.h,block2.y+block2.h)
    left = max(block1.x,block2.x)
    right = min(block1.x+block1.w,block2.x+block2.w)
    ao = (bottom-top)*(right-left)
    total = ab1+ab2-ao
    return (ao,total)

#METRICS 
#ORIGINAL 
#Correct detected track (CDT) or True Positive (TP):
def CDT():
    correctlyTracked=0
    for key,traj in grountTrajectories.items():
        corresponding = traj.maxTrajectory
        GTlength = len(traj.blocks)
        new = 0
        spatialO = 0
        spatialT = 0
        spatial = 0
        NUM = 0
        for frame,block in traj.assigned.items():
            if(block.trajectory == corresponding):
                new+=1
                o,t = areasOfDetections(block,traj.blocks[frame])
                spatialO += o
                spatialT += t
                spatial +=o/t 
                NUM += 1

        if(new/GTlength > treshold and spatial/NUM>=treshold): #and spatialO/spatialT>treshold):
            correctlyTracked+=1
    mbyprint("CORRECTLY TRACKED: "+str(correctlyTracked))
    return {"CDT":correctlyTracked,"TP":correctlyTracked/NUMBER_OF_GT}

#False alarm track (FAT) of False Positive (FP):           
def FAT():
    
    
    invalid = 0
    for key,traj in generatedTrajectories.items():
        maxframe = None
        spatialO = 0
        spatialT = 0 
        spatial = 0 
        NUM = 0
        counter = 0
        size = len(traj.blocks)
        maxFor = traj.maxFor
        if(not maxFor):
            maxFor = traj.getMaxGT()
            
        
        if(maxFor):
            size = min(len(traj.blocks),len(maxFor.blocks))
            maxframe = max([f for f in maxFor.blocks])
            minframe = min([f for f in maxFor.blocks])
            for f,block in traj.blocks.items():
                if(not maxframe) or (f <= maxframe):
                    if(block.isUsed() and block.assignedBlock.trajectory == maxFor.id):
                        counter += 1
                        o,t = areasOfDetections(block,block.assignedBlock)
                        spatialO += o
                        spatialT += t
                        spatial += o/t
                        NUM += 1

                    
            isInValid = counter/size <= treshold or spatial/NUM <= treshold#or (spatialO/spatialT)<= treshold
        else:
            
            isInValid = True
            
        if(isInValid):
            invalid+=1
            
    mbyprint("INCORRECT TRACKED [wrong metric]"+str(invalid))
    return {"FAT":invalid,"FP":invalid/NUMBER_OF_GENERATED}
                   
#Track detection failure (TDF):             
def TDF():
    failedTracked=0
    for key,traj in grountTrajectories.items():
        corresponding = traj.maxTrajectory
        GTlength = len(traj.blocks)
        new = 0
        spatialO = 0
        spatialT = 0
        for frame,block in traj.assigned.items():
            o,t = areasOfDetections(block,traj.blocks[frame])
            spatialO += o
            spatialT += t
            if(block.trajectory == corresponding):
                new+=1

        if(new/GTlength < treshold or spatialO/spatialT<treshold):
            failedTracked+=1
    mbyprint("FAILED TRACKED: "+str(failedTracked)) 
    return {"TDF":failedTracked,"TDF":failedTracked/NUMBER_OF_GT}
               
#STRUCTURA      
# Track Fragmentation (TF): - Number of TG, that are fragmented
def TF():
    fragmented = 0 
    fragmentedLarge = 0 
    average = 0
    for key,traj in grountTrajectories.items():
        if(len(traj.assigned_trajectories)>1):
            fragmented +=1
            trajs = []
            actual = None
            counter = 0
            for f,t in traj.assigned.items():
                if(t.trajectory == actual):
                    counter+=1
                else:
                    if(actual):
                        trajs.append((actual,counter))
                    counter = 0
                    actual = t.trajectory
            trajs.append((actual,counter))
            trajs = [d for d in trajs if d[1]>1]
            if(len(trajs)>0):
                merged = []
                
                curr = trajs[0]
                for i in range(1,len(trajs)):
                    if(trajs[i-1][0]==trajs[i][0]):
                        curr = (curr[0],trajs[i][1]+curr[1])
                    else:
                        merged.append(curr) 
                        curr = trajs[i]
                merged.append(curr) 
                average += len(merged)
                if(len(merged)>1):
                    fragmentedLarge+=1
            else:
                average += 1
        else:
            average += 1
    mbyprint("FRAGMENTED :"+str(fragmented))
    mbyprint("FRAGMENTED - SURE:"+str(fragmentedLarge))
    mbyprint("AVERAGE FRAGMENTATION:"+str(average/len(grountTrajectories)))
    return {"FRAG-B":fragmented/NUMBER_OF_GT,"FRAG":fragmentedLarge/NUMBER_OF_GT,"FRAG-AVG":(average/len(grountTrajectories))}
    
#SWAP TF    
def STF():
    #OPTION WHERE TO END AFTER END
    swap = 0 
    longSwap = 0 
    average = 0
    for key,traj in generatedTrajectories.items():
        counter = 1
        trajs = []
        actual = None
        for f,b in traj.blocks.items():
            if(b.isUsed()):
                if(b.assignedBlock.trajectory == actual):
                    counter+=1
                else:
                    if(actual):
                        trajs.append((actual,counter))
                    counter = 0
                    actual = b.assignedBlock.trajectory
        trajs.append((actual,counter))
        if(len(trajs)>1):
            swap +=1
            average += len(set([t[0] for t in trajs]))
            trajectory = grountTrajectories[trajs[0][0]]
            last = trajectory.blocks[max(trajectory.blocks)].frame
            first = trajectory.blocks[min(trajectory.blocks)].frame
            for f,b in traj.blocks.items():
                if(b.isUsed() and b.frame <= last and b.frame >= first):
                    if(b.assignedBlock.trajectory != trajectory):
                        longSwap+=1
                        break
                    
            
    mbyprint("SWAP:"+str(swap))
    mbyprint("SWA-B:"+str(swap-longSwap))
    mbyprint("SWAP-A:"+str(longSwap))
    mbyprint("SWAP-AVG:"+str(average/len(generatedTrajectories)))
    return {"SWAP":swap/NUMBER_OF_GENERATED,"SWAP-B":(swap-longSwap)/NUMBER_OF_GENERATED,"SWAP-A":longSwap/NUMBER_OF_GENERATED,"SWAP-AVG":(average/len(generatedTrajectories))}
             
#HOTA
def IoU():
    #I will use already assigned detections 
    gt = []
    gen = []
    TP = 0
    FN = 0
    FP = 0
    GENUSED = 0
    [gt.extend(det) for det in [traj.blocks.values() for f,traj in grountTrajectories.items()]]
    [gen.extend(det) for det in [traj.blocks.values() for f,traj in generatedTrajectories.items()]]
    
    for block in gt:
        if(block.hasAssigned):
            o,u=areasOfDetections(block,block.hasAssigned)
            
            if((o/u) > 0.3):
                TP += 1
            else:
                FP += 1
            GENUSED += 1
        else:
            FN += 1
    FP+=min(len(gen)-GENUSED,FN) #NUMBER OF ALL generated - that that are assigned / Since we are not generating (In the current momonet) TG detection in each frame, we can use the number of FN -
    mbyprint("TP "+str(TP)+" FP "+str(FP)+" FN "+str(FN)+" TOTAL"+str(TP+FN+FP)+" TOTAL  GENERATED "+str(len(gen)))
    val = TP/(TP+FN+FP)
    mbyprint("DetA "+str(val))
    return {"P-DetA":val}
    
def ASS_Iou():
    #HERE IS THE PROBLEM ... WE DO NOT HAVE 100% Ground truth, because 
    frequencies = []
    assigned = []
    results = []
    resultsAll={}
       
    for id,trajectory in grountTrajectories.items():
        minFrame = min([frame for frame in trajectory.blocks])
        maxFrame = max([frame for frame in trajectory.blocks])
        frequency = (maxFrame-minFrame)/len(trajectory.blocks)
        target = trajectory.maxTrajectory
        if target:
            assigned.append(target)
            TPA = 0
            FNA = 0
            FPA = 0
            for f,block in trajectory.blocks.items():
                if(block.hasAssigned):
                    if(block.hasAssigned.trajectory == target):
                        TPA+=1
                    else:
                        FNA+=1
                else:
                    FNA+=1
            frequencies.append(frequency)
            extra = [b for f,b in generatedTrajectories[target].blocks.items()if(b.frame<(minFrame-2*frequency) or b.frame>(maxFrame+2*frequency))]
            FPA = min(int(len(extra)/frequency),3) #BECAUSE TRAJECTORY OF OPENCV NEVER END 
            Iou = TPA/(TPA+FNA+FPA)
            results.append(Iou)
            resultsAll[trajectory.id]=[Iou,TPA,FNA,FPA]
        else: 
            FNA = len(trajectory.blocks)
    
    mbyprint("IGNORED GENERATED TRAJECTORIES: -NOT ALL TRAJECTORIES ARE IN GT "+str(len(generatedTrajectories)-len(assigned)))
    #mbyprint("ALL "+str(resultsAll))
    value = sum(results)/len(results)
    mbyprint("AssA: "+str(value))
    return {"P-AssA":value}
                       
def PSEUDO_HOTA(detA,AssA):
    import math
    hota = math.sqrt(detA*AssA)
    mbyprint("HOTA:"+str(hota))
    return {"P-HOTA":hota }

#RUN AND BASIC STUF
def run(gt,tracker):
    groundTruthFile = pd.read_csv(gt, ",", header=None)
    
    for det in groundTruthFile.values.tolist():
        if(det[1] not in grountTrajectories):
            grountTrajectories[det[1]] = Trajectory(det[1])
        grountTrajectories[det[1]].add(det)

    generatedFile = pd.read_csv(tracker, ",", header=None)  
    for det in generatedFile.values.tolist():
        if(det[1] not in generatedTrajectories):
            generatedTrajectories[det[1]] = Trajectory(det[1])
        generatedTrajectories[det[1]].add(det)
        if(det[0]not in frames):
            frames[det[0]] = []
        frames[det[0]].append(Block(det))
    result={}
    generateAbsoluteMapping()
    try:
        result.update(checkCoverage())
    except:
        mbyprint("MYT check FAILED")
    global NUMBER_OF_GT
    global NUMBER_OF_GENERATED
    NUMBER_OF_GT = len(grountTrajectories)
    NUMBER_OF_GENERATED = len(generatedTrajectories)
    if(NUMBER_OF_GT ==0):
        print("WUT")
        
    result.update({"GT":NUMBER_OF_GT})
    result.update({"GEN":NUMBER_OF_GENERATED})
    result.update({"OG":NUMBER_OF_GT/NUMBER_OF_GENERATED})
    result.update(checkCoverageAbsolute())

    result.update(CDT())
    result.update(FAT())
    result.update(TDF())
    result.update(TF())
    result.update(STF())

    #HOTA
    result.update(coverageLocalizationHOTA_LocA())
    result.update(IoU())
    result.update(ASS_Iou())
    result.update(PSEUDO_HOTA(result["P-DetA"],result["P-AssA"]))
    return result

#FOR SORTING OF RESULTS IN DEFINED ORDER
def methodSort(txt):
    if("csrt" in txt):
        return 2
    if("boost" in txt):
        return 3
    if("kcf" in txt):
        return 4
    if("tld" in txt):
        return 5
    if("mosse" in txt):
        return 6
    if("medianflow" in txt):
        return 7
    if("mil" in txt):
        return 8
    return 1

def metricSort(txt):
    if("video" in txt):
        return 0.0
    if("CDT" in txt or "TP" in txt):
        return 0.05
    if("FAT" in txt or "FP" in txt):
        return 0.1
    if("TDF" in txt):
        return 0.2
    
    if("FRAG" in txt):
        if("FRAG-S" in txt):
            return 1.1 
        if("FRAG" == txt):
            return 1
        return 1.2
    
    if("SWAP" in txt):
        if("SWAP-A" in txt):
            return 2.5
        if("SWAP-B" in txt):
            return 2.25
        if("SWAP-AVG" in txt):
            return 2.75
        return 2
    
    if("HOTA" in txt or "P-" in txt):
        return 3
    return 4 

def printTable(results,nm):
    print()
    print("\section{%s}"%(nm))
    print("""
\\begin{tabular}{|| c | c | c | c | c | c | c | c | c | c | c | c | c | c | c | c ||} 
\hline""")
    labels = set()
    [labels.update(r.keys()) for r in results.values()]
    methods = set()
    [methods.add(r) for r in results.keys()] 
    methods = [x for x in methods]
    methods.sort(key = lambda x: methodSort(x))
    methods.sort(key = lambda x: results[x].get("video","z"))
    #methods = ["2259",  "csrt",  "kcf",  "tld", "mosse",  "medianflow",  "mil",  "boosting"]
    metVal = "METHODS & "
    print(metVal+" & ".join(["\\verb|"+str(r.split("\\")[-1].split("_")[-1].split(".")[0])+"|" for r in methods])+" \\\\ ")
    print(" \hline")
    labels = [x for x in labels]
    labels.sort(key= lambda x: metricSort(x))
    for lab in labels:
        if(lab not in toDisplay):
            continue
        string = lab
        best,worst = {
            "CDT":("MAX","MIN"),
            "FAT":("MIN","MAX"),
            "TP":("MAX","MIN"),
            "FP":("MIN","MAX"),
            "TDF":("MIN","MAX"),
            "FRAG-B":("MIN","MAX"),
            "FRAG-AVG":("MIN","MAX"),
            "FRAG":("MIN","MAX"),
            "SWAP-A":("MIN","MAX"),
            "SWAP":("MIN","MAX"),
            "SWAP-B":("MIN","MAX"),
            "FP":("MIN","MAX"),
            "SWAP-AVG":("MIN","MAX"),
            }.get(lab,("MAX","MIN"))
        vals = [x.get(lab,"MISS") for k,x in results.items()]
        minV = min(vals)
        maxV = max(vals)
        
        for fil in methods:
            v = results[fil].get(lab,"MISS")
            try:
                txt = str(round(v,3)) 
            except:
                txt = str(v)
            if(v == maxV and not v == minV):
                txt = "\\"+best+"{"+txt+"}"
            if(v == minV and not v == maxV):
                txt = "\\"+worst+"{"+txt+"}"
                
            string+=" & "+txt
        print(string+" \\\\  ")
        print(" \hline")  
    print("""\end{tabular}
          """) 
    
    
def printTableCombined(results,nm):
    print()
    print("\section{%s}"%(nm))
    print("""
\\begin{center}
\\begin{tabular}{|| c | c | c | c | c | c | c | c | c | c | c | c | c | c | c | c ||} 
\hline""")
    labels = set()
    [labels.update(r.keys()) for r in results.values()]
    pureMethods = set()
    pureMethods = list(set([str(r.split("\\")[-1].split("_")[-1].split(".")[0]) for r in results.keys()])) 
    pureMethods.sort(key = lambda x: methodSort(x))
    #pureMethods.sort(key = lambda x: results[x].get("video","z"))
    #methods = ["2259",  "csrt",  "kcf",  "tld", "mosse",  "medianflow",  "mil",  "boosting"]
    print("METHODS & "+" & ".join(["\\verb|"+r+"|" for r in pureMethods])+" \\\\ ")
    print(" \hline")
    labels = [x for x in labels]
    labels.sort(key= lambda x: metricSort(x))
    for lab in labels:
        if(lab not in toDisplay):
            continue
        string = lab
        best,worst = {
            "CDT":("MAX","MIN"),
            "FAT":("MIN","MAX"),
            "TP":("MAX","MIN"),
            "FP":("MIN","MAX"),
            "TDF":("MIN","MAX"),
            "FRAG-B":("MIN","MAX"),
            "FRAG-AVG":("MIN","MAX"),
            "FRAG":("MIN","MAX"),
            "SWAP-A":("MIN","MAX"),
            "SWAP":("MIN","MAX"),
            "SWAP-B":("MIN","MAX"),
            "FP":("MIN","MAX"),
            "SWAP-AVG":("MIN","MAX"),
            }.get(lab,("MAX","MIN"))
        vals = [sum([x.get(lab,"MISS") for k,x in results.items() if tar in k])/len([x.get(lab,"MISS") for k,x in results.items() if tar in k]) for tar in pureMethods]
        minV = min(vals)
        maxV = max(vals)
        
        for fil in pureMethods:
            vals = [x.get(lab,"MISS") for k,x in results.items() if fil in k]
            v = sum(vals)/len(vals)
            #v = results[fil]
            try:
                txt = str(round(v,3)) 
            except:
                txt = str(v)
            if(v == maxV and not v == minV):
                txt = "\\"+best+"{"+txt+"}"
            if(v == minV and not v == maxV):
                txt = "\\"+worst+"{"+txt+"}"
                
            string+=" & "+txt
        print(string+" \\\\  ")
        print(" \hline")  
    print("""\end{tabular}
\end{center}
          """)    
    

#METHODS TO REATE A NEEDE DATA
ap = argparse.ArgumentParser()
ap.add_argument("-g", "--gt", type=str,
    help="path to ground truth")
ap.add_argument("-t", "--tracker", type=str,
    help="File with generated trajectories")
ap.add_argument("-m", "--mine", type=str,default="",
    help="mine - the file with Traged(mine) trajectories")
#If mine == mix - create and mix of data AVG and so on

ap.add_argument("-x", "--target", type=str,
    help="The video(name of vide) to be displayed")
ap.add_argument("-a", "--all", type=bool,default=False,
    help="The variant to create a mix of hardcoded data")
ap.add_argument("-c", "--combined", type=bool,default=False,
    help="The variant to create a combined result over the multiple videos")
args = vars(ap.parse_args())

#Metrics to display -> hardly ever are needed all
#toDisplay = set(["video","TP","FP","FRAG","FRAG-AVG","SWAP","SWAP-AVG","SWAP-B","SWAP-A","P-DetA","P-HOTA","P-AssA","P-LocA"]) #FULL VERSION 
toDisplay = set(["video","TP","FP","TDF","FRAG","SWAP","SWAP-B","SWAP-A","P-DetA","P-HOTA","P-AssA"])

#treshold for metrics
treshold = 0.30

# The variant to create a combined result over the multiple videos
if(args["combined"]):
    grountTrajectories = {}
    generatedTrajectories = {}
    frames = {}
    plan = {}
    coverage = {}
    
    #video = "duke"
    #plan.update({
    #    ".\MEASURED_DATA\GT_DATA\%s\gt\gt.txt"%(video):[".\MEASURED_DATA\OPENCV\%s_tld.txt"%(video),".\MEASURED_DATA\OPENCV\%s_mosse.txt"%(video),'.\MEASURED_DATA\OPENCV\%s_boosting.txt'%(video),".\MEASURED_DATA\OPENCV\%s_csrt.txt"%(video),".\MEASURED_DATA\OPENCV\%s_kcf.txt"%(video),".\MEASURED_DATA\OPENCV\%s_medianflow.txt"%(video),".\MEASURED_DATA\OPENCV\%s_mil.txt"%(video)],
    #})
    
    #video = "001_Cannon_FHD"
    #plan.update({
    #    ".\MEASURED_DATA\GT_DATA\%s\gt\gt.txt"%(video):[".\MEASURED_DATA\OPENCV\%s_tld.txt"%(video),".\MEASURED_DATA\OPENCV\%s_mosse.txt"%(video),'.\MEASURED_DATA\OPENCV\%s_boosting.txt'%(video),".\MEASURED_DATA\OPENCV\%s_csrt.txt"%(video),".\MEASURED_DATA\OPENCV\%s_kcf.txt"%(video),".\MEASURED_DATA\OPENCV\%s_medianflow.txt"%(video),".\MEASURED_DATA\OPENCV\%s_mil.txt"%(video)],
    #})
    #
    #video = "tram_2"
    #plan.update({
    #    ".\MEASURED_DATA\GT_DATA\%s\gt\gt.txt"%(video):[".\MEASURED_DATA\OPENCV\%s_tld.txt"%(video),".\MEASURED_DATA\OPENCV\%s_mosse.txt"%(video),'.\MEASURED_DATA\OPENCV\%s_boosting.txt'%(video),".\MEASURED_DATA\OPENCV\%s_csrt.txt"%(video),".\MEASURED_DATA\OPENCV\%s_kcf.txt"%(video),".\MEASURED_DATA\OPENCV\%s_medianflow.txt"%(video),".\MEASURED_DATA\OPENCV\%s_mil.txt"%(video)],
    #})
    
    #EVALUATION CSRT X TRAGED
    #mine = "40_2198.txt" 
    #mine = ".\MEASURED_DATA\TRAGED\%s"%(mine)
    #video = "duke"
    #plan.update({
    #    ".\MEASURED_DATA\GT_DATA\%s\gt\gt.txt"%(video):[mine,".\MEASURED_DATA\OPENCV\%s_csrt.txt"%(video)],
    #})
    #mine = "921_2198.txt" 
    #mine = ".\MEASURED_DATA\TRAGED\%s"%(mine)
    #video = "kradez_stred"
    #plan.update({
    #    ".\MEASURED_DATA\GT_DATA\%s\gt\gt.txt"%(video):[mine,".\MEASURED_DATA\OPENCV\%s_csrt.txt"%(video)],
    #})
    #mine = "922_2198.txt" 
    #mine = ".\MEASURED_DATA\TRAGED\%s"%(mine)
    #video = "rvacka_stred"
    #plan.update({
    #    ".\MEASURED_DATA\GT_DATA\%s\gt\gt.txt"%(video):[mine,".\MEASURED_DATA\OPENCV\%s_csrt.txt"%(video)],
    #})
    ########################################################################################################
    #mine = "43_2259.txt" 
    #mine = ".\MEASURED_DATA\TRAGED\%s"%(mine)
    #video = "001_Cannon_FHD"
    #plan.update({
    #    ".\MEASURED_DATA\GT_DATA\%s\gt\gt.txt"%(video):[mine,".\MEASURED_DATA\OPENCV\%s_csrt.txt"%(video)],
    #})
    #mine = "48_2259.txt" 
    #mine = ".\MEASURED_DATA\TRAGED\%s"%(mine)
    #video = "002_Cannon_FHD"
    #plan.update({
    #    ".\MEASURED_DATA\GT_DATA\%s\gt\gt.txt"%(video):[mine,".\MEASURED_DATA\OPENCV\%s_csrt.txt"%(video)],
    #})
 
    #mine = "470_2259.txt" 
    #mine = ".\MEASURED_DATA\TRAGED\%s"%(mine)
    #video = "tram_2"
    #plan.update({
    #    ".\MEASURED_DATA\GT_DATA\%s\gt\gt.txt"%(video):[mine,".\MEASURED_DATA\OPENCV\%s_csrt.txt"%(video)],
    #})
    #
    #mine = "920_2259.txt" 
    #mine = ".\MEASURED_DATA\TRAGED\%s"%(mine)
    #video = "rvacka_pravo"
    #plan.update({
    #    ".\MEASURED_DATA\GT_DATA\%s\gt\gt.txt"%(video):[mine,".\MEASURED_DATA\OPENCV\%s_csrt.txt"%(video)],
    #})
    #
    #mine = "928_2259.txt" 
    #mine = ".\MEASURED_DATA\TRAGED\%s"%(mine)
    #video = "kradez_pravo"
    #plan.update({
    #    ".\MEASURED_DATA\GT_DATA\%s\gt\gt.txt"%(video):[mine,".\MEASURED_DATA\OPENCV\%s_csrt.txt"%(video)],
    #})
    #OLD
    ##############################################
    #mine = "40_2198.txt" 
    #mine = ".\MEASURED_DATA\TRAGED\%s"%(mine)
    #video = "duke"
    #plan.update({
    #    ".\MEASURED_DATA\GT_DATA\%s\gt\gt.txt"%(video):[mine,".\MEASURED_DATA\OPENCV\%s_tld.txt"%(video),".\MEASURED_DATA\OPENCV\%s_mosse.txt"%(video),'.\MEASURED_DATA\OPENCV\%s_boosting.txt'%(video),".\MEASURED_DATA\OPENCV\%s_csrt.txt"%(video),".\MEASURED_DATA\OPENCV\%s_kcf.txt"%(video),".\MEASURED_DATA\OPENCV\%s_medianflow.txt"%(video),".\MEASURED_DATA\OPENCV\%s_mil.txt"%(video)],
    #})
    
    #mine = "470_2259.txt" 
    #mine = ".\MEASURED_DATA\TRAGED\%s"%(mine)
    #video = "tram_2"
    #plan.update({
    #    ".\MEASURED_DATA\GT_DATA\%s\gt\gt.txt"%(video):[mine,".\MEASURED_DATA\OPENCV\%s_tld.txt"%(video),'.\MEASURED_DATA\OPENCV\%s_boosting.txt'%(video),".\MEASURED_DATA\OPENCV\%s_csrt.txt"%(video),".\MEASURED_DATA\OPENCV\%s_kcf.txt"%(video),".\MEASURED_DATA\OPENCV\%s_mil.txt"%(video)],
    #})
    
    #mine = "928_2259.txt" 
    #video = "kradez"
    #plan.update({
    #    ".\MEASURED_DATA\GT_DATA\%s\gt\gt.txt"%(video):[mine,".\MEASURED_DATA\OPENCV\%s_tld.txt"%(video),".\MEASURED_DATA\OPENCV\%s_mosse.txt"%(video),'.\MEASURED_DATA\OPENCV\%s_boosting.txt'%(video),".\MEASURED_DATA\OPENCV\%s_csrt.txt"%(video),".\MEASURED_DATA\OPENCV\%s_kcf.txt"%(video),".\MEASURED_DATA\OPENCV\%s_medianflow.txt"%(video),".\MEASURED_DATA\OPENCV\%s_mil.txt"%(video)],
    #})
    #mine = "920_2259.txt" 
    #video = "rvacka"
    #plan.update({
    #    ".\MEASURED_DATA\GT_DATA\%s\gt\gt.txt"%(video):[mine,".\MEASURED_DATA\OPENCV\%s_tld.txt"%(video),".\MEASURED_DATA\OPENCV\%s_mosse.txt"%(video),'.\MEASURED_DATA\OPENCV\%s_boosting.txt'%(video),".\MEASURED_DATA\OPENCV\%s_csrt.txt"%(video),".\MEASURED_DATA\OPENCV\%s_kcf.txt"%(video),".\MEASURED_DATA\OPENCV\%s_medianflow.txt"%(video),".\MEASURED_DATA\OPENCV\%s_mil.txt"%(video)],
    #})
    #mine = "48_2259.txt" 
    #video = "namesti2"
    #plan.update({
    #    ".\MEASURED_DATA\GT_DATA\%s\gt\gt.txt"%(video):[mine,".\MEASURED_DATA\OPENCV\%s_tld.txt"%(video),".\MEASURED_DATA\OPENCV\%s_mosse.txt"%(video),'.\MEASURED_DATA\OPENCV\%s_boosting.txt'%(video),".\MEASURED_DATA\OPENCV\%s_csrt.txt"%(video),".\MEASURED_DATA\OPENCV\%s_kcf.txt"%(video),".\MEASURED_DATA\OPENCV\%s_medianflow.txt"%(video),".\MEASURED_DATA\OPENCV\%s_mil.txt"%(video)],
    #})
    #mine =  "470_2259.txt"
    #video = "tramstop"
    #plan.update({
    #    ".\MEASURED_DATA\GT_DATA\%s\gt\gt.txt"%(video):[mine,".\MEASURED_DATA\OPENCV\%s_tld.txt"%(video),".\MEASURED_DATA\OPENCV\%s_mosse.txt"%(video),'.\MEASURED_DATA\OPENCV\%s_boosting.txt'%(video),".\MEASURED_DATA\OPENCV\%s_csrt.txt"%(video),".\MEASURED_DATA\OPENCV\%s_kcf.txt"%(video),".\MEASURED_DATA\OPENCV\%s_medianflow.txt"%(video),".\MEASURED_DATA\OPENCV\%s_mil.txt"%(video)],
    #})
    
    alls = {} 
    for gt,lst in plan.items():
        results={}
        for tracker in lst:
            grountTrajectories = {}
            generatedTrajectories = {}
            frames = {}
            coverage = {}
            results.update({tracker:run(gt,tracker)})
        alls.update(results)
    printTableCombined(alls,"COMBINED")
    exit(0)
    
if(not args["target"] and not  args["all"]):
    grountTrajectories = {}
    generatedTrajectories = {}
    frames = {}
    gt = args["gt"]
    tracker =args["tracker"]
    result={}
    coverage = {}
    print(run(gt,tracker))
else:
    grountTrajectories = {}
    generatedTrajectories = {}
    frames = {}
    
    coverage = {}
    mine = "MEASURED_DATA\TRAGED\\"+args["mine"] 
    video = args["target"] 
    plan = {
        #".\MEASURED_DATA\GT_DATA\%s\gt\gt.txt"%(video):[mine,".\MEASURED_DATA\OPENCV\%s_tld.txt"%(video),'.\MEASURED_DATA\OPENCV\%s_boosting.txt'%(video),".\MEASURED_DATA\OPENCV\%s_csrt.txt"%(video),".\MEASURED_DATA\OPENCV\%s_kcf.txt"%(video)],
        ".\MEASURED_DATA\GT_DATA\%s\gt\gt.txt"%(video):[".\MEASURED_DATA\OPENCV\%s_tld.txt"%(video),".\MEASURED_DATA\OPENCV\%s_mosse.txt"%(video),'.\MEASURED_DATA\OPENCV\%s_boosting.txt'%(video),".\MEASURED_DATA\OPENCV\%s_csrt.txt"%(video),".\MEASURED_DATA\OPENCV\%s_kcf.txt"%(video),".\MEASURED_DATA\OPENCV\%s_medianflow.txt"%(video),".\MEASURED_DATA\OPENCV\%s_mil.txt"%(video)],
        #".\MEASURED_DATA\GT_DATA\%s\gt\gt.txt"%(video):[mine,'.\MEASURED_DATA\OPENCV\%s_boosting.txt'%(video),".\MEASURED_DATA\OPENCV\%s_csrt.txt"%(video),".\MEASURED_DATA\OPENCV\%s_kcf.txt"%(video),".\MEASURED_DATA\OPENCV\%s_mil.txt"%(video)],
        #".\MEASURED_DATA\GT_DATA\%s\gt\gt.txt"%(video):[mine,".\MEASURED_DATA\OPENCV\%s_tld.txt"%(video),".\MEASURED_DATA\OPENCV\%s_mosse.txt"%(video),'.\MEASURED_DATA\OPENCV\%s_boosting.txt'%(video),".\MEASURED_DATA\OPENCV\%s_csrt.txt"%(video),".\MEASURED_DATA\OPENCV\%s_kcf.txt"%(video),".\MEASURED_DATA\OPENCV\%s_medianflow.txt"%(video),".\MEASURED_DATA\OPENCV\%s_mil.txt"%(video)],
    }
        
    results={}
    if(args["all"]):
        results={}
        planing = {            
            #"duke":["40_2198.txt","40_2259.txt"],
            #"kradez_stred":["921_2198.txt"],
            #"rvacka_stred":["922_2198.txt"],
            ##WIDE
            #"001_Cannon_FHD":["43_2259.txt"],
            #"002_Cannon_FHD":["48_2198.txt","48_2259.txt"],
            "tram_1":["469_2259.txt"],
            #"tram_2":["470_2259.txt"],
            #"rvacka_pravo":["920_2259.txt"],
            #"kradez_pravo":["928_2259.txt"]
            }
        if(args["mine"]=="MIX"):
            planing = {
                "duke":["40_2198.txt"],
                "kradez_stred":["921_2198.txt"],
                "rvacka_stred":["922_2198.txt"],
                #WIDE
                "001_Cannon_FHD":["43_2259.txt"],
                "002_Cannon_FHD":["48_2259.txt"],
                "tram_2":["470_2259.txt"],
                "rvacka_pravo":["920_2259.txt"],
                "kradez_pravo":["928_2259.txt"]
            }
        for video,mineList in planing.items():
            grountTrajectories = {}
            generatedTrajectories = {}
            frames = {}
            coverage = {}
            treshold = 0.30
            gt = ".\MEASURED_DATA\GT_DATA\%s\gt\gt.txt"%(video)
            tracker =".\MEASURED_DATA\OPENCV\%s_csrt.txt"%(video)
            data = run(gt,tracker)
            data.update({"video":video})
            results.update({tracker:data})
            #continue
            for mine in mineList:
                grountTrajectories = {}
                generatedTrajectories = {}
                frames = {}
                coverage = {}
                tracker = ".\MEASURED_DATA\TRAGED\%s"%(mine)
                data = run(gt,tracker)
                data.update({"video":video})
                results.update({tracker+str("-video"):data})
        printTable(results,video)
    else:
        alls = {} 
        for gt,lst in plan.items():
            results={}
            for tracker in lst:
                grountTrajectories = {}
                generatedTrajectories = {}
                frames = {}
                coverage = {}
                results.update({tracker:run(gt,tracker)})
            printTable(results,video)

