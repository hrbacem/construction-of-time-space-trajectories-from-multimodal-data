import cv2
import math

class FramesDetections:
    def __init__(self):
        self.generated = []
        self.unmatched = []
    
    def addGeneratedDetection(self,backGenerated):
        self.generated.append(backGenerated)
        
    def addUnmatchedDetection(self,detection):
        self.unmatched.append(detection)
        
    def containsBoth(self):
        return (len(self.generated)>0 and len(self.unmatched)>0)
            
class DetectionConnector:
    def __init__(self):
        pass
    
    def sortToFrames(self,generated,unmatched):
        frames = {}
        for det in generated:
            try:
                frames[det.frame].addGeneratedDetection(det)
            except:
                frame = FramesDetections()
                frame.addGeneratedDetection(det)
                frames[det.frame] = frame
                
        for det in unmatched:
            try:
                frames[det.frame].addUnmatchedDetection(det)
            except:
                frame = FramesDetections()
                frame.addUnmatchedDetection(det)
                frames[det.frame] = frame
                
        return frames
                
    def central_distance(self,det1,det2):
        x = det1.center_x - det2.center_x
        y = det1.center_y - det2.center_y
        _distance = math.sqrt(x**2+y**2) 
        return _distance
    
    def count_diffs(self,det1,det2):
        half_width = (det1.width+det1.width)/4
        half_height = (det1.height+det2.height)/4
        top = abs(det1.top - det2.top)
        bottom = abs(det1.bottom - det2.bottom)
        left = abs(det1.left - det2.left)
        right = abs(det1.right - det2.right)
        return top, bottom, right, left, half_width, half_height
    
    def connectable(self,top, bottom, right, left,half_width, half_height):
        if(max(top, bottom)<=half_height/2 and max(right, left)<half_width/2):
            return True  
        if(max(top, bottom)>half_height or max(right, left)>half_width):
            return False
        return False
           
    def addUnmatchedToTrajectories(self,mapping):
        for generated,unmatched in mapping.items():
            trajectory = generated.target_trajectory
            if(trajectory):    
                unmatched.real_frame = generated.real_frame
                unmatched.real_frame = generated.real_frame
                trajectory.addReMatchedDetection(unmatched)
                trajectory.removeGenerated(generated)      
                   
    def tryMatchNearest(self,frame):
        mapping = {}
        for unm in frame.unmatched:
            mapping[unm] = {}
            for gen in frame.generated:
                mapping[unm][gen] = self.central_distance(unm,gen)
                
        bestCombinations = {k:min(v.items(),key=lambda x:x[1])[0] for k,v in mapping.items()}
        finnal_connection = {}
        for u,g in bestCombinations.items():
            top, bottom, right, left, half_width, half_height = self.count_diffs(u,g)
            if(self.connectable(top, bottom, right, left,half_width, half_height)):
                finnal_connection[g]=u

        return finnal_connection
            
    def connectDetections(self,newDetections,unmatched):
        self.sortedToFrames = self.sortToFrames(newDetections,unmatched)
        connection = {}
        # First iteration
        # Walk throught frames, that contains both types of detections
        for frame in self.sortedToFrames.values():
            if frame.containsBoth() :
                connection.update(self.tryMatchNearest(frame))
        return connection
                
class DetectionEnricher:
    def enrich(self,frames,video):
        # reading the input
        cap = cv2.VideoCapture(video)
        fps = int(cap.get(cv2.CAP_PROP_FPS))
        width  = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))   # float `width`
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))  # float `height`

        current_frame = 0
        while(True):
            ret, frame = cap.read()
            try:
                cur_frames = frames[current_frame]
            except:
                cur_frames=[]
            if(ret):
                for detection in cur_frames:
                    x = int(detection.center_x)
                    y = int(detection.center_y)
                    hw = max(1,int(detection.width/2))
                    hh = max(1,int(detection.height/2))
                    
                    crop_img = frame[max(0,y-hh):min(y+hh,height), max(0,x-hw):min(x+hw,width)]
                    detection.crop = crop_img
                current_frame+=1
                
            else:
                break
            del frame
    def sortDetectionsToFrames(self,backGeneratedDets):
        frames = {}
        for detection in backGeneratedDets:
            try:
                frames[detection.real_frame].append(detection)
            except:
                frames[detection.real_frame]=[detection]
        return frames
    
    def enrichInterdetections(self,backGeneratedDet,video):
        sortedFrames = self.sortDetectionsToFrames(backGeneratedDet)
        self.enrich(sortedFrames,video)
