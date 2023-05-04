import cv2
from Common.Functions  import * 
import argparse
  
# THIS FILE IS FOR DEVELOPER - VISUALIZATION OF GENERATED INTERDETECTIONS
  
def cropLoader(frames,video):
    # reading the input
    cap = cv2.VideoCapture(video)
    fps = int(cap.get(cv2.CAP_PROP_FPS))
    width  = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

    current_frame = 0
    while(True):
        ret, frame = cap.read()
        try:
            cur_frames = frames[current_frame]
        except:
            cur_frames=[]
        if(ret):
            #substracted = cv2.subtract(frame, cv2.imread('referenceImage\\duke_reference.png'))
            for det in cur_frames:
                x = int(det.center_x)
                y = int(det.center_y)
                hw = int(det.width/2)
                hh = int(det.height/2)
                
                det._top = int(y-hh)
                det._left  = int(x-hw)
                det._bottom = int(det.height + det.top)
                det._right = int(det.width + det.left)
                
                #cv2.rectangle(frame, (x-hw,y-hh), (x+hw,y+hh), color)
                crop = frame[det._top:det._bottom, det._left:det._right]
                det.crop = crop
                
                det._bottom = int(det._top + det.crop.shape[0])
                det._right = int(det._left + det.crop.shape[1])
                
                #crop = frame[y-hh:y+hh, x-hw:x+hw]
                
            current_frame+=1
            if cv2.waitKey(1) & 0xFF == ord('s'):
                break   
        else:
            break
  
  
def main(frames,video,outuput_file="outputnam.mp4"):
    # reading the input
    cap = cv2.VideoCapture(video)
    fps = int(cap.get(cv2.CAP_PROP_FPS))
    width  = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

    output = cv2.VideoWriter(outuput_file,cv2.VideoWriter_fourcc(*'DIVX'),fps , (width, height))
    #output2 = cv2.VideoWriter("outputnam.mp4",cv2.VideoWriter_fourcc(*'DIVX'),fps , (width, height))
    current_frame = 0
    while(True):
        ret, frame = cap.read()
        try:
            cur_frames = frames[current_frame]
        except:
            cur_frames=[]
        if(ret):
            #substracted = cv2.subtract(frame, cv2.imread('referenceImage\\duke_reference.png'))
            for detection in cur_frames:
                x = int(detection["center_x"])
                y = int(detection["center_y"])
                hw = int(detection["width"]/2)
                hh = int(detection["height"]/2)

                color = detection["color"]
                cv2.rectangle(frame, (x-hw,y-hh), (x+hw,y+hh), color)

                if(detection["origin"]=="Origin.Original"):
                    cv2.line(frame, (x-hw,y-hh), (x+hw,y+hh), color,thickness = 5)
                    
                if(detection["origin"]=="Origin.Interpolated"):
                    cv2.line(frame, (x,y-hh), (x,y+hh), color,thickness = 2)  
                                
                if(detection["origin"]=="Origin.Exterpolated"):
                    cv2.rectangle(frame, (x-1,y-1), (x+1,y+1), color,thickness = 5)
                    cv2.rectangle(frame, (x-hw,y-hh), (x+hw,y+hh), color)
                    cv2.line(frame, (x-hw,y), (x+hw,y), color,thickness = 2) 
                    
                if(detection["origin"]=="Origin.Rematched"):
                    cv2.line(frame, (x-hw,y-hh), (x+hw,y+hh), color,thickness = 5)
                    cv2.line(frame, (x,y-hh), (x,y+hh), (255,255,255),thickness = 2)  
                    const=30
                    cv2.imwrite('rematch/img'+str(detection["frame"])+'_'+str(randomInt(0,255))+'.png',frame[max(0,y-hh-const):min(height,y+hh+const),max(0,x-hw-const):min(width,x+hw+const)]) 
                

            #output2.write(substracted)
            
            output.write(frame)
            current_frame+=1
            cv2.imshow("output", frame)
            if cv2.waitKey(1) & 0xFF == ord('s'):
                break   
        else:
            break
  
    cv2.destroyAllWindows()
    output.release()
    cap.release()
  
import json
def loadJSON(file):
    f = open(file)
    data = json.load(f)
    f.close()
    return data

def addColors(trajs):
    for key,vals in trajs.items():
        color = (randomInt(0,255),randomInt(0,255),randomInt(0,255))
        for detection in vals:
            detection["color"] = color
            
def transformToFrame(trajs):
    all_detections = []
    [all_detections.extend(vals) for key,vals in trajs.items()]
    frames = {}
    for detection in all_detections:
        try:
            frames[detection["real_frame"]].append(detection)
        except:
            frames[detection["real_frame"]]=[detection]
    return frames

def argumentParser():
    parser = argparse.ArgumentParser()
    def_video =  'F:\\VIDEOLYTICS\\NOAUDIO\\namesti.mp4'
    def_json = "namesti_backgenerated.json"
    def_json = "namesti_detections.json"
    parser.add_argument("--json","-j",help = "Filename of generated detections.",default = def_json,type=str,required=False)
    parser.add_argument("--video","-v",help = "Video to fill with backgenerated detections.",default = def_video,type=str,required=False)
    parser.add_argument("--output_file","-o",help = "Name of generated video.",default = def_video,type=str,required=False)
    
    return parser.parse_args()

def interdetectionsToFrame(interdetections):
    frames = {}
    for interdetection in interdetections:
        try:
            frames[interdetection.real_frame].append(interdetection)
        except:
            frames[interdetection.real_frame]=[interdetection]
    return frames

def loadInterdetectionsCrops(interdetections,video):
    frameInterdetection = interdetectionsToFrame(interdetections)
    cropLoader(frameInterdetection,video)

def backGenerateVideo(json_file,video,output_file):
    trajs = loadJSON(json_file)
    addColors(trajs)
    frames = transformToFrame(trajs)
    main(frames,video,output_file)

 
if __name__ == "__main__":
    args = argumentParser()
    json_file = args.json
    video = args.video
    output_file = args.output_file
    backGenerateVideo(json_file,video,output_file)