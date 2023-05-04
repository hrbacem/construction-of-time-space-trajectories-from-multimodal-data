import argparse

from Database.DBConnector  import * 
from Structures.DB_Structures import *
from Anotation.Paint import *
from Database.DBConnector  import * 
from Structures.DB_Structures import *
from PIL import Image, ImageDraw
from random import randint


class COLORED:
    #The code is used from the SO 
    #https://stackoverflow.com/questions/287871/how-do-i-print-colored-text-to-the-terminal
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'
    
    def yellow(msg):
        return (COLORED.YELLOW+str(msg)+ COLORED.ENDC)
        
    def red(msg):
        return (COLORED.RED+str(msg)+ COLORED.ENDC)
        
    def blue(msg):
        return (COLORED.BLUE+str(msg)+ COLORED.ENDC)
        
    def cyan(msg):
        return (COLORED.CYAN+str(msg)+ COLORED.ENDC)
        
    def green(msg):
        return (COLORED.GREEN+str(msg)+ COLORED.ENDC)

#from tabulate import tabulate
class Statistic:
    
    def generate(self,all):
        v_all,v_miss,v_correct,v_sub_join,v_over_join,v_mix,single = 0,0,0,0,0,0,0
         
        for info in all:
            v_all += info["all"]
            v_miss += info["miss"]
            v_correct += info["correct"]
            v_sub_join += info["sub_join"]
            v_over_join += info["over_join"]
            v_mix += info["mix"]
            single += info["sing_value"] 
        print("MISS: "+str(v_miss/v_all))
        print("CORRECT: "+str(v_correct/v_all))
        print("SUB_JOINED: "+str(v_sub_join/v_all))
        print("OVER_JOINED: "+str(v_over_join/v_all))
        print("MIXED: "+str(v_mix/v_all))
        print("MERGED: "+str(single/len(all)))
        print()
        print("%s & %s & %s & %s & %s & %s & %s \\\\ \hline"%(info["camera"],round(v_correct/v_all, 2),round(v_sub_join/v_all, 2),round(v_over_join/v_all, 2),round(v_mix/v_all, 2),round(v_miss/v_all, 2),round(single/len(all), 2)))
            
        

class Controler:
       
    def loadCameraShape(camera):
        """Load shape of the camera."""
        connector = SingletonConnector.getInstance()
        query = "SELECT * FROM camera WHERE id = %s LIMIT 1"%camera
        results = connector.fetchResults(query)
        if(results):
            camera = Camera(results[0])
            return camera.width, camera.height
        
    def loadDetections(detections):
        """Load detections by given list od ids."""
        connector = SingletonConnector.getInstance()
        ids = "("+", ".join([str(d) for d in detections]) + ")"
        query = "SELECT * FROM detection WHERE ID IN %s"%ids
        results = connector.fetchResults(query)
        if(results):
            detections = [Detection(i) for i in results]
            return detections

class DisplayTrajectories:

    def __init__(self,width,height,woff,hoff):
        self.width = width
        self.height = height
        self.woff = woff
        self.hoff = hoff
        self.color = []
        n = 100
        for i in range(n):
            self.color.append('#%06X' % randint(0, 0xFFFFFF))
          
    def displayDetections(self,annotated,generated):
        """Display -create a image- given trajectories VS generated trajectories."""
        #This function is prepared to display the trajectories with errors - Try to make a  best visibility 
        #First display the shortest trajectories 
        annotated.sort(key=lambda x: len(x),reverse=True)
        generated.sort(key=lambda x: len(x),reverse=True)
        #Make a new img
        new_image = Image.new('RGB',(self.width,self.height), (250,250,250))    
        #Generated and Annotated trajectories are going to be over each other
        # So we will first diplay generated trajectories because generated have a more detections 
        for gen in generated:
            for detection in gen:
                image=Image.fromarray(detection.image)
                new_image.paste(image,(detection.left,detection.top))
        
        
        for ann in annotated:
            for detection in ann:
                image=Image.fromarray(detection.image)
                new_image.paste(image,(detection.left,detection.top))
           
        #Prepare to draw over the imgs    
        draw = ImageDraw.Draw(new_image) 
        counter=0
        #LETS DRAW A SYMBOLS REPRESENTING ANNOTATED VS GENERATED
        #Annotated -single color
        #Generated - with borders
        #AGAIN -First generated 
        #NOTICE - a little offset for better visibility
        for gen in generated:
            color = self.color[counter]
            color2 = self.color[(counter+5)%len(self.color)]
            counter = (counter+1)%len(self.color)
            for detection in gen:
                draw.ellipse((detection.center_x, detection.center_y,detection.center_x+self.hoff, detection.center_y+self.woff), fill = color, outline =color2)

        counter+=5    
        for ann in annotated:
            color = self.color[counter]
            counter = (counter+1)%len(self.color)
            for detection in ann:
                draw.ellipse((detection.center_x-self.hoff, detection.center_y-self.woff,detection.center_x, detection.center_y), fill = color, outline =color)
        
        title= "Annotated: "+str(len(annotated))+" X Generated: "+str(len(generated))
        new_image.show(title=title)
        
class GroupEvaluation:
    
    def __init__(self,camera,model,display="",mapping = False):
        self.camera = camera
        self.display = display
        self.mapping = mapping
        if model:
            self.model = model
        else :
            self.model = self._loadLatestModel(camera)
            print("MODEL (LATEST) : "+str(self.model))      
    
    def run(self):
        self.annotated = self._loadAnnotatedTrajectories(self.camera)
        self.generated = self._loadGeneratedTrajectories(self.camera,self.model)
        self.connected,self.backConnected = self._connect(self.annotated,self.generated)
        results = self._splitToCategories(self.connected,self.backConnected)
        if(self.display!=""):
            self._makeVisualization()
        return results 
    
    
    #FUNCTIONS TO GENERATE REPORT
    def _getRest(self,rest,used):
        return [k for k in rest if k not in used]
    
    def _printDictionary(self, dictionary):
        for key, value in dictionary.items():
            print(str(key)+" : "+", ".join([str(v) for v in value]))
    
    def _printMapping(self,txt,_list):
        """Print out mapping X to Y if there is someting to print."""
        if len(_list) > 0:
            print(txt)
            self._printDictionary(_list)
        
    def _splitToCategories(self, connected,backConnected):
        """GENERATE REPORT, and split to basic cases."""
        self.annotated_NoGenerated = {key:value for key, value in connected.items() if len(value) < 1}
        self.annotated_OneGenerated = {key:value for key, value in connected.items() if len(value) == 1}
        self.annotated_MultipleGenerated = {key:value for key, value in connected.items() if len(value) > 1}
        
        
        #Since we are using only generated trajectories that match atleast one of annotated,
        #generated_NoGenerated should be 0 everything
        self.generated_NoGenerated = {key:value for key, value in backConnected.items() if len(value) < 1} 
        self.generated_OneGenerated = {key:value for key, value in backConnected.items() if len(value) == 1}
        self.generated_MultipleAnnoted = {key:value for key, value in backConnected.items() if len(value) > 1}

        #Now we will make 5 interisting categories -> 
        # 1- Annotated with no corresponding generated - STRANGE - CAN BE, because the whole video is not proccesed
        # 2- Matching one to one annotated X generated - GOAL
        # 3- Annotated with more generated (but generated correspond only to one )  - NOT BAD -> CAN BE CONNECTED LATER
        # 4- Generated with more annotated (but annotated correspond only to one ) - BAD -> TWO REAL TRAJECTORIES ARE CONNECTED TO EACH OTHER -> CAN BE FIXED BY Changing a rules to more strict
        # 5- Many to many -> Annotated corresponfing to multiple generated - BAD/HELL -> THE SUM OF PREVIOS -> NOT EASY TO FIX, BUT!! Can BE because object are too far a way or two close to each other
        self.oneAnnotatedToOneGenerated = { key:value for key, value in self.annotated_OneGenerated.items() if value[0] in self.generated_OneGenerated}
        self.oneAnnotatedToMultipleGeneratedWithOne = { key:value for key, value in self.annotated_MultipleGenerated.items() if len([x for x in value if x in self.generated_MultipleAnnoted] ) ==0 }
        self.oneGeneratedToMultipleAnnotatedWithOne = { key:value for key, value in self.generated_MultipleAnnoted.items() if len([x for x in value if x in self.annotated_MultipleGenerated] ) ==0 }
        self.multipleAnnotatedToMultipleGenerated = { key:value for key, value in self.annotated_MultipleGenerated.items() if len([x for x in value if x in self.generated_MultipleAnnoted] )>0 } 
        self.multipleAnnotatedToMultipleGenerated.update({ key:value for key, value in self.annotated_OneGenerated.items() if len([x for x in value if x in self.generated_MultipleAnnoted] )>0 }) 
        #THERE CAN BE A CASE WE DONT KNOW YET -> SHOULD END UP HERE ()
        rest = [k for k in connected] #ALL TRAJECTORIES
        # Generade (&connected) - generated trajectories intersectioned with annotated       
        v_all  = len(connected)
        print("Annotated total :"+str(v_all)+" Generade (&connected):"+str(len(backConnected)))

        # 1- Annotated with no corresponding generated
        v_miss = len(self.annotated_NoGenerated)
        print(COLORED.cyan("Annotated trajectories with no generated :"+str(v_miss)))
        if(len(self.annotated_NoGenerated)>0):
            print("Check if whole video is proccesed")
        print()
        rest = self._getRest(rest,self.annotated_NoGenerated)
        
        
        
        # 2- Matching one to one annotated X generated - GOAL
        v_correct = len(self.oneAnnotatedToOneGenerated)
        print(COLORED.green("One Annotated to one Generated: "+str(v_correct)))
        if(self.mapping):
            self._printMapping("ANNOTATED : GENERATED",self.oneAnnotatedToOneGenerated)
        print()
        rest = self._getRest(rest,self.oneAnnotatedToOneGenerated)
        
                
        # 3- Annotated with more generated (but generated correspond only to one ) 
        v_sub_join = len(self.oneAnnotatedToMultipleGeneratedWithOne)
        print(COLORED.blue("One Annotated to multiple Generated with exactly one annotated: "+str(v_sub_join)))
        if(self.mapping):
            self._printMapping("ANNOTATED : GENERATED",self.oneAnnotatedToMultipleGeneratedWithOne)
        print()
        rest = self._getRest(rest,self.oneAnnotatedToMultipleGeneratedWithOne) 
        
        
        # 4- Generated with more annotated (but annotated correspond only to one )
        v_over_join = len(self.oneGeneratedToMultipleAnnotatedWithOne)
        print(COLORED.yellow("One Generated to multiple Annotated with exactly one generated: "+str(v_over_join)))
        if(self.mapping):
            self._printMapping("GENERATED : ANNOTATED", self.oneGeneratedToMultipleAnnotatedWithOne)
        print()
        rest = self._getRest(rest,self.oneGeneratedToMultipleAnnotatedWithOne)
           
        
        # 5- Many to many -> Annotated corresponfing to multiple generated 
        v_mix = len(self.multipleAnnotatedToMultipleGenerated)
        print(COLORED.red("Multiple Annotated to Multiple Generated: "+str(v_mix)))
        if(self.mapping):
            self._printMapping("ANNOTATED : GENERATED",self.multipleAnnotatedToMultipleGenerated)
            print("+")
            gens = set()
            [gens.update(value) for key, value in self.multipleAnnotatedToMultipleGenerated.items()]
            [gens.update(value) for key, value in self.oneAnnotatedToMultipleGeneratedWithOne.items()]
            multGen = {key:backConnected[key] for key in gens if(len(backConnected[key])>1)}
            self._printMapping("GENERATED : ANNOTATED",multGen)
        print()
        rest = self._getRest(rest,self.multipleAnnotatedToMultipleGenerated)
        
        if(self.mapping): 
            warning = COLORED.cyan(" (If configuration specified fps is less than video - coverage cannot be 100%)")    
            print("Annotated : coverage (with less than 100%)" +warning)
            for key, value in connected.items():
                annotatedSize = len(self.annotated[key])
                allGenerated = set()
                [allGenerated.update(self.generated[k]) for k in value]
                intersectioned = allGenerated.intersection(self.annotated[key])
                matchingSize = len(intersectioned)
                match = matchingSize/annotatedSize
                if(match < 1):
                    print(str(key)+" : "+str(match))
            print()
                 
        if rest :
            print("Trajectories that are not categorized:")
            print(rest)
            print("ANNOTATED : GENERATED")
            [print(str(k) +" : "+ str(connected[k])) for k in rest]
            
        print("Single value representation: ",(v_correct*4+3*v_sub_join+2*v_over_join+v_mix)/(v_all*4))
        results = {
            "camera":self.camera,
            "all":v_all,
            "miss":v_miss,
            "correct":v_correct,
            "sub_join":v_sub_join,
            "over_join":v_over_join,
            "mix":v_mix,
            "sing_value":(v_correct*4+3*v_sub_join+2*v_over_join+v_mix)/(v_all*4)   
            }
        print(results)
        return results
    
    def _loadDetectionsToDisplay(self,mixed):
        """Load detections to display - get imgs"""
        toDisplay = []
        for tup in mixed:
            annotated = []
            for i in tup[0]:
                annotated.append(Controler.loadDetections(self.annotated[i])) 
            real = []  
            for i in tup[1]:
                real.append(Controler.loadDetections(self.generated[i])) 
            toDisplay.append((annotated,real))
        return toDisplay
        
    def _makeVisualization(self):
        """Generate img for the trajectories."""
        
        #GET DATA to create template for visualization
        w,h = Controler.loadCameraShape(self.camera)
        displayer = DisplayTrajectories(w,h,5,5)
        #create groups -> MAKE a GRAPHS (BIPART-GRAPH) ANNOTATED X GENERATED 
        toDisplay = []
        while(len(self.connected)>0):
            annotated = set()
            an = next(iter(self.connected))
            annotated.add(an)
            real = set(self.connected.pop(an))

            sa = len(annotated)
            sr = len(real)
            while True:
                for r in real:
                    annotated.update(self.backConnected.pop(r,[]))
                    
                for a in annotated:
                    real.update(self.connected.pop(a,[]))
                if(sa == len(annotated) and sr == len(real)):
                    break
                sa = len(annotated)
                sr = len(real)
            toDisplay.append((annotated,real))
            
        # FILTER OUT NOT INTERESTING DATA
        if(self.display == "ALL"):
            pass
        elif (self.display.startswith("MUL")):
            toDisplay = [v for v in toDisplay if len(v[0])>1 or len(v[1])>1]
        elif (self.display.startswith("MIX")):
            toDisplay = [v for v in toDisplay if len(v[0])>1]
        else: 
            toDisplay = []                
        toDisplay = self._loadDetectionsToDisplay(toDisplay)
        
        #DIPLAY DATA
        for comb in toDisplay:
            ann = comb[0]
            gen = comb[1]
            displayer.displayDetections(ann,gen)         
            
    def _connect(self,annotated,generated):
        """Generate connection of ANNOTATED VS GENERATED trajectories. RETURN """
        connected = {}
        backConnected = {}
        for akey, avalue in annotated.items():
            connected[akey] = []
            for gkey, gvalue in generated.items():
                if(avalue & gvalue):
                    connected[akey].append(gkey)
                    if(gkey not in backConnected):
                        backConnected[gkey] = []
                    backConnected[gkey].append(akey)                
        return connected, backConnected               
                
    def _loadAnnotatedTrajectories(self,camera): 
        """Load annotated trajectories from the database."""
        connector = SingletonConnector.getInstance()
        query = "SELECT ID FROM ANNOTATED_TRAJECTORY WHERE camera = %s"%camera
        results = connector.fetchResults(query)
        if(results):
            annotated = {}
            for fetched in results:
                id = fetched[0]
                query = "SELECT DETECTION FROM ANNOTATED_DETECTION WHERE TRAJECTORY = %s"%id
                dets = connector.fetchResults(query)
                if(not dets):
                    annotated[id] = set()
                else:
                    annotated[id] = set([d[0] for d in dets])
            return annotated
        else: 
            return []
        
    def _loadGeneratedTrajectories(self,camera,model):
        """Load trajectories generated by traged."""
        connector = SingletonConnector.getInstance()
        query = "SELECT ID FROM TRAJ WHERE camera = %s AND TRAJ_MODEL = %s"%(camera,model)
        results = connector.fetchResults(query)
        if(results):
            generated = {}
            for fetched in results:
                id = fetched[0]
                query = "SELECT DETECTION FROM TRAJ_DETECTION WHERE TRAJ = %s"%id
                dets = connector.fetchResults(query)
                if(not dets):
                    generated[id] = set()
                else:
                    generated[id] = set([d[0] for d in dets])
            return generated
        else: 
            return set()
         
    def _loadLatestModel(self,camera):
        """Load the latest model """
        connector = SingletonConnector.getInstance()
        query = "SELECT MAX(TRAJ_MODEL) FROM TRAJ WHERE camera = %s "%(camera)
        results = connector.fetchResults(query)
        if(results):
            return int(results[0][0])

def argumentParser():
    parser = argparse.ArgumentParser()
    parser.add_argument("--camera","-c", action='append', help = "Id of camera in database.",type=int,required=True)
    parser.add_argument("--model","-m",help = "Id of model- if not defined latest will be used.",type=int,required=False,default=None)
    parser.add_argument("--display","-d",help = "Display trajectories.[ALL,MIX-MIXED TRAJECTORIES,MUL-ONE ANNOTATED TO MORE GENERATED.)]",type=str,required=False,default="")
    parser.add_argument("--mapping","-t",help = "Display mapping of annotated to generated.",type=bool,required=False,default=False)
    return parser.parse_args()

if __name__ == '__main__':
    args = argumentParser()
    camera = args.camera
    model = args.model
    display = args.display
    mapping = args.mapping
    
    if(len(camera)>0):
        all = []
        for c in camera:
            try:
                print("Camera: "+str(c))
                all.append(GroupEvaluation(c,model,display,mapping).run())
            except Exception as e:
                print("NO DATA")
        Statistic().generate(all)
    else:
        result = GroupEvaluation(camera[0],model,display,mapping).run()
        
        
        