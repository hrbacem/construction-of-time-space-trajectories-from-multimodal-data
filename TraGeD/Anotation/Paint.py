from tkinter import *
from PIL import Image, ImageTk

import keyboard

from threading import Thread

from Database.DBConnector  import * 
from Structures.DB_Structures import *

#RE-USED PYTHON 
class Controler:
       
    def loadFrame(camera):
        connector = SingletonConnector.getInstance()
        query = "SELECT * FROM camera WHERE id = %s LIMIT 1"%camera
        results = connector.fetchResults(query)
        if(results):
            camera = Camera(results[0])
            return camera.width, camera.height, camera.fps
        
    def loadFrameBySeqNm(camera,seq):
        connector = SingletonConnector.getInstance()
        query = "SELECT * FROM frame WHERE camera = %s AND sequence_number = %s LIMIT 1"%(camera,seq)
        results = connector.fetchResults(query)
        if(results):
            frame = Frame(results[0])
            frame.loadDetections("PERSON")
            return frame
        return None
    
    def storeToDatabaze(camera,comment,detectionIds):
        connector = SingletonConnector.getInstance()
        query = "INSERT INTO ANNOTATED_TRAJECTORY (CAMERA, COMMENT) VALUES (%s,'%s') RETURNING ID" % (camera,comment)
        cursor = connector.getCursor()
        cursor.execute(query)
        id = cursor.fetchone()[0]
        values = ', '.join(["(%s,%s)"%(i,id) for i in detectionIds])
        query = "INSERT INTO ANNOTATED_DETECTION (DETECTION,TRAJECTORY) VALUES %s" % (values)
        cursor.execute(query)
        connector.commit()
        return id
    
    def removeDetectionFromTrajectory(trajectory,detection):
        connector = SingletonConnector.getInstance()
        query = "DELETE FROM ANNOTATED_DETECTION WHERE TRAJECTORY = %s AND DETECTION = %s" % (trajectory,detection)
        cursor = connector.getCursor()
        cursor.execute(query)
        connector.commit()
                
    def loadMultipleFrameBySeqNm(camera,seq,limit):
        connector = SingletonConnector.getInstance()
        query = "SELECT * FROM frame WHERE camera = %s AND sequence_number in %s LIMIT %s" % (camera,seq,limit)
        results = connector.fetchResults(query)
        if(results):
            dets = {}
            for res in results: 
                frame = Frame(res)
                frame.loadDetections()
                dets[frame.sequence_number] = frame
            return dets
        return None
    
    def getSequenceNumber(frame):
        connector = SingletonConnector.getInstance()
        query = "SELECT sequence_number FROM frame WHERE id = %s LIMIT 1"%frame
        results = connector.fetchResults(query)
        if(results):
            return results[0][0]
        return None
       
    def getSequenceNumbers(camera):
        connector = SingletonConnector.getInstance()
        query = "SELECT MAX(sequence_number) FROM frame WHERE camera = %s LIMIT 1"%camera
        results = connector.fetchResults(query)
        maximum = results[0][0]
        query = "SELECT MIN(sequence_number) FROM frame WHERE camera = %s LIMIT 1"%camera
        results = connector.fetchResults(query)
        minimum = results[0][0]
        return minimum,maximum
        
    def loadDetection(detection):
        connector = SingletonConnector.getInstance()
        query = "SELECT * FROM detection WHERE id = %s LIMIT 1"%detection
        results = connector.fetchResults(query)
        if(results):
            detection = Detection(results[0])
            return detection

    def deleteAnnotatedTrajectories(trajectory):
        query = "DELETE FROM ANNOTATED_DETECTION WHERE TRAJECTORY = %s"%trajectory
        connector = SingletonConnector.getInstance()
        connector.executeQuery(query)
        query = "DELETE FROM ANNOTATED_TRAJECTORY WHERE ID = %s"%trajectory
        connector.executeQuery(query)
        
    def loadAnnotatedTrajectories(trajectory):
        connector = SingletonConnector.getInstance()
        subquery = "(SELECT DETECTION FROM ANNOTATED_DETECTION WHERE TRAJECTORY = %s)"%trajectory
        query = "SELECT * FROM detection WHERE ID IN %s"%subquery
        results = connector.fetchResults(query)
        if(results):
            detections = [Detection(i) for i in results]
            return detections
        
    def loadGeneratedTrajectories(trajectory):
        connector = SingletonConnector.getInstance()
        subquery = "(SELECT DETECTION FROM TRAJ_DETECTION  WHERE TRAJ = %s)"%trajectory
        query = "SELECT * FROM detection WHERE ID IN %s"%subquery
        results = connector.fetchResults(query)
        if(results):
            detections = [Detection(i) for i in results]
            return detections
        
    def loadGeneratedInterdetections(trajectory):
        connector = SingletonConnector.getInstance()
        query = "SELECT * FROM INTERDETECTION WHERE TRAJECTORY = %s"%trajectory
        results = connector.fetchResults(query)
        if(results):
            detections = [Detection.constructFromInterdetection(i) for i in results]
            return detections
        
    def loadAnnotatedTrajectoriesInfo(camera):
        connector = SingletonConnector.getInstance()
        query = "SELECT * FROM ANNOTATED_TRAJECTORY WHERE camera = %s "%camera
        results = connector.fetchResults(query)
        if(results):
            trajs = [(i[0],i[1]) for i in results]
            return trajs
        return []
            
class Anotations:
    
    def __init__(self,camera,interdetections=False):
        obj = Paint(camera,interdetections=interdetections)              
                
class Paint(object):
    #THIS CLASS IS ORIGINALY ON TEMPLATE FROM THE INTERNET - https://gist.github.com/nikhilkumarsingh/85501ee2c3d8c0cfa9d1a27be5781f06
    DEFAULT_PEN_SIZE = 5.0
    DEFAULT_COLOR = 'black'

    def __init__(self,camera,diff=None,interdetections=False):
        """Create canvas and run loop."""
        #This GUI app is just a prototype and is still in progres, because time to time annotators have a different suggestion how to change/upgrade app.
        width, height, fps = Controler.loadFrame(camera)
        self.display_interdetections = interdetections
        if diff == None:
            diff = fps
          
        #Defining a gui -> positions of buttons and another controllers  
        #DATA   
        minimum,maximum = Controler.getSequenceNumbers(camera)
        self.root = Tk()
        self.root.title("Annotaion tool")   
        self.root.grid_columnconfigure(4, weight=1, uniform="fred") 
        self.root.grid_columnconfigure(1, weight=1, uniform="fred")  
        self.root.configure(background='grey')   
        self.maximumSequenceNumber = maximum
        
        self.padding = 3 
        
        #INFORMATION
        cameraVariable = StringVar()
        cameraVariable.set("Camera: "+str(camera))
        self.camera_label = Label( self.root, textvariable=cameraVariable, relief=RAISED )
        self.camera_label.grid(sticky="nsew",padx=self.padding,pady=self.padding,row=0, column=0)
        
        sequenceVariable = StringVar()
        sequenceVariable.set("Sequences: ["+str(minimum)+","+str(maximum)+"]")
        self.sequence_label = Label( self.root, textvariable=sequenceVariable, relief=RAISED )
        self.sequence_label.grid(sticky="nsew",padx=self.padding,pady=self.padding,row=0, column=2)
        
        #CONTROL
        keyboard.on_press_key("left arrow", lambda _: self._prevDetection())
        self.next_button = Button(self.root, text='PREV ←', command=self._prevDetection)
        self.next_button.grid(sticky="nsew",padx=self.padding,pady=self.padding,row=1, column=0)
        
        keyboard.on_press_key("up arrow", lambda _: self._nextFrameDetection())
        self.nextframe_button = Button(self.root, text='NEXT FRAMES ↑', command=self._nextFrameDetection)
        self.nextframe_button.grid(sticky="nsew",padx=self.padding,pady=self.padding,row=0, column=1)
        
        keyboard.on_press_key("right arrow", lambda _: self._nextDetection())
        self.next_button = Button(self.root, text='NEXT →', command=self._nextDetection)
        self.next_button.grid(sticky="nsew",padx=self.padding,pady=self.padding,row=1, column=2)
        
        keyboard.on_press_key("down arrow", lambda _: self._prevFrameDetection())
        self.prev_button = Button(self.root, text='PREV ↓', command=self._prevFrameDetection)
        self.prev_button.grid(sticky="nsew",padx=self.padding,pady=self.padding,row=1, column=1)
        
        
        keyboard.on_press_key("ctrl", lambda _: self._addDetection())
        self.add_button = Button(self.root, text='ADD [ctrl]', command=self._addDetection)
        self.add_button.grid(sticky="nsew",padx=self.padding,pady=self.padding,row=2, column=0)
        
        keyboard.on_press_key("enter", lambda _: self._storeTrajectory())
        self.store_button = Button(self.root, text='STORE ↩', command=self._storeTrajectory)
        self.store_button.grid(sticky="nsew",padx=self.padding,pady=self.padding,row=2, column=1)
        
        keyboard.on_press_key("del", lambda _: self._returnBack())
        self.back_button = Button(self.root, text='BACK [del]', command=self._returnBack)
        self.back_button.grid(sticky="nsew",padx=self.padding,pady=self.padding,row=2, column=2)
        
        #DISPLAY ANNOTATED
        #LABEL
        trajVariable = StringVar()
        trajVariable.set("ANNOTATED TRAJECTORY: ")
        self.traj_label = Label( self.root, textvariable=trajVariable, relief=RAISED )
        self.traj_label.grid(sticky="nsew",padx=self.padding,pady=self.padding,row=3, column=0)
              
        #OPTIONS  
        try:
            annotated_trajs = Controler.loadAnnotatedTrajectoriesInfo(camera)
        except Exception as e:
            print('message: '+ str(e))
            annotated_trajs = []
            
        self.annotated_OPTIONS = []
        self.ids_to_trajectories = {}
        for i in annotated_trajs:
            id = i[0]
            comment = i[1]
            msg = str(id)+" - "+str(comment)
            self.annotated_OPTIONS.append(msg)
            self.ids_to_trajectories[msg] = id
        self.annotated_variable = StringVar(self.root)
        self.annotated_menu = None
        if(len(self.annotated_OPTIONS)>0):
            self.annotated_variable.set(self.annotated_OPTIONS[0]) # default value
            self.annotated_menu = OptionMenu(self.root, self.annotated_variable, *self.annotated_OPTIONS)
            self.annotated_menu.grid(sticky="nsew",padx=self.padding,pady=self.padding,row=3, column=1)
        
        self.trajectory_button_display = Button(self.root, text='SHOW', command=self._displayTrajectory)
        self.trajectory_button_display.grid(sticky="nsew",padx=self.padding,pady=self.padding,row=3, column=2)
        
        self.trajectory_button_edit = Button(self.root, text='SQUARE VIEW', command=self._squareTrajectory)
        self.trajectory_button_edit.grid(sticky="nsew",padx=self.padding,pady=self.padding,row=4, column=0)
        
        self.trajectory_button_cleare = Button(self.root, text='CLEARE', command=self._clearePage)
        self.trajectory_button_cleare.grid(sticky="nsew",padx=self.padding,pady=self.padding,row=4, column=1)
        
        self.trajectory_button_delete = Button(self.root, text='DELETE', command=self._deleteTrajectory)
        self.trajectory_button_delete.grid(sticky="nsew",padx=self.padding,pady=self.padding,row=4, column=2)
        
        #EDIT PROPERTIES
        
        #DIFFERENCE
        diffVariable = StringVar()
        diffVariable.set("DIFFERENCE: ")
        self.diff_label = Label( self.root, textvariable=diffVariable, relief=RAISED )
        self.diff_label.grid(sticky="nsew",padx=self.padding,pady=self.padding,row=0, column=3)
        
        self.difference_text= Text(self.root,height=1,width=30)
        self.difference_text.grid(sticky="nsew",padx=self.padding,pady=self.padding,row=0, column=4)
        
        self.difference_button = Button(self.root, text='USE', command=self._setDiff)
        self.difference_button.grid(sticky="nsew",padx=self.padding,pady=self.padding,row=0, column=5)
        
        #SEQUENCE NUMBER
        swequenceVariable = StringVar()
        swequenceVariable.set("SEQUENCE NUMBER: ")
        self.swequence_label = Label( self.root, textvariable=swequenceVariable, relief=RAISED )
        self.swequence_label.grid(sticky="nsew",padx=self.padding,pady=self.padding,row=1, column=3)
                  
        self.seqence_text= Text(self.root,height= 1,width=30)
        self.seqence_text.grid(sticky="nsew",padx=self.padding,pady=self.padding,row=1, column=4)
        
        self.jump_button = Button(self.root, text='JUMP TO SEQUENCE', command=self._jumpToSeq)
        self.jump_button.grid(sticky="nsew",padx=self.padding,pady=self.padding,row=1, column=5)
        
        
        #ID TRAJECTORIES
        generatedVariable = StringVar()
        generatedVariable.set("ID OF GENERATED TRAJECTORY: ")
        self.generated_label = Label( self.root, textvariable=generatedVariable, relief=RAISED )
        self.generated_label.grid(sticky="nsew",padx=self.padding,pady=self.padding,row=2, column=3)
        
        self.generated_text= Text(self.root,height=1,width=30)
        self.generated_text.grid(sticky="nsew",padx=self.padding,pady=self.padding,row=2, column=4)
        
        self.detectionRemove_button = Button(self.root, text='SHOW & LOAD', command=self._showAndLoadGenerated)
        self.detectionRemove_button.grid(sticky="nsew",padx=self.padding,pady=self.padding,row=2, column=5)
        
        #Annotated Detection
        generatedVariable = StringVar()
        generatedVariable.set("ID OF ANNOTATED TRAJECTORY: ")
        self.generated_label = Label( self.root, textvariable=generatedVariable, relief=RAISED )
        self.generated_label.grid(sticky="nsew",padx=self.padding,pady=self.padding,row=3, column=3)
        
        self.detectionRemove_text= Text(self.root,height= 1,width=30)
        self.detectionRemove_text.grid(sticky="nsew",padx=self.padding,pady=self.padding,row=3, column=4)
        
        self.detectionRemove_button = Button(self.root, text='REMOVE DETECTION', command=self._detectionRemove)
        self.detectionRemove_button.grid(sticky="nsew",padx=self.padding,pady=self.padding,row=3, column=5)
            
        #COMMENT         #DATA FOR TRAJECTORY
        commentVariable = StringVar()
        commentVariable.set("COMMENT FOR TRAJECTORY: ")
        self.comment_label = Label( self.root, textvariable=commentVariable, relief=RAISED )
        self.comment_label.grid(sticky="nsew",padx=self.padding,pady=self.padding,row=4, column=3)
        
        self.comment_text= Text(self.root,height= 1, width=50)
        self.comment_text.grid(sticky="nsew",padx=self.padding,pady=self.padding,row=4, column=4)
    
             
        self.choose_size_button = Scale(self.root, from_=1, to=500, orient=HORIZONTAL,command= self._scaleImgs)
        self.choose_size_button.grid(sticky="nsew",padx=self.padding,pady=self.padding,row=4, column=5) #NOT FOR NOW
        
        #Last row -> Vizualization
        header = self._getHeightOfGridCells(0,3)
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        new_screen_height = screen_height - header
        new_screen_width = screen_width*(new_screen_height/screen_height)
        self.wscale = float(new_screen_width/width-0.1)
        self.hscale = float(new_screen_height/height-0.1)
        self.height = new_screen_height*1.1
        self.width = new_screen_width*1.1
        self.c = Canvas(self.root, bg='white', width=self.width, height=self.height)        
        self.c.grid(sticky="nsew",padx=self.padding,pady=self.padding,row=5, column=0, columnspan=7)
                      
        #SET PROPERTIES NEEDED TO RUN 
        self.detections =[]
        self.head = 0
        self.frameDetections = []
        self.latest = 0   
        self.current = 0
        self.coeficient = 1
        self.camera = camera
        self.difference = diff
        self._clearTextInput(self.difference_text)
        self._insertTextInput(self.difference_text,self.difference)  
        self.latestDetection = None
        self.sequenceNumber = minimum       
        self.cachedDets = {} 
        self.cachedDetsLOCK=[]    
        #CREATE A FIRST DETECTION
        self._nextDetection()
        self.setup()
        self.root.mainloop()

    def _scaleImgs(self,value):
        self.coeficient = 1+(int(value)/100)
        detection = self.frameDetections[self.current]
        self._insertDetection(detection)

    def _showAndLoadGenerated(self):
        self.root.config(cursor="wait")
        trajectory = int(int(self.generated_text.get("1.0",END)))
        self._restartCanvas()
        
        if not self.display_interdetections :
            #LOAD GENERATED
            try:
                detections = Controler.loadGeneratedTrajectories(trajectory)
            except Exception as e:
                print('message: '+ str(e))
                detections = []
            
            self.detections = detections
            for detection in detections:
                self._insertDetection(detection) # SET OPACITY,self.display_interdetections)
                self.latest+=1
        else:
            #LOAD REGENERATED
            if self.display_interdetections:
                try:
                    interdetections = Controler.loadGeneratedInterdetections(trajectory)
                except Exception as e:
                    print('message: '+ str(e))
                    interdetections = []
                if interdetections:
                    for detection in interdetections:
                        self._insertDetection(detection)
                        self.latest+=1
                    
        self.root.config(cursor="")
           
    def _getHeightOfGridCells(self,bottom,top):
        # PLACE TO COUNT SIZE OF HEADER - IS NOT NEEDED RN
        return 350

    def _clearTextInput(self,variable):
        variable.delete("1.0","end")
        
    def _insertTextInput(self, variable,input):
        variable.insert(END, str(input)) 
   
    def _storeTrajectory(self):
        comment = str(self.comment_text.get("1.0",END))
        self._clearTextInput(self.comment_text)
        ids = []
        newDetections = []
        for det in self.detections:
            if(det.id not in ids):
                ids.append(det.id)
                newDetections.append(det)
        self.detections = newDetections

        if(not ids):
            return
        print("("+', '.join([str(i) for i in ids])+")")
        
        try:
            id = Controler.storeToDatabaze(self.camera,comment,ids)
        except Exception as e:
            print('message: '+ str(e))
            return 
        
        msg = str(id)+" - "+str(comment)
        self.annotated_OPTIONS.append(msg)
        self.ids_to_trajectories[msg] = id
        self.c.delete("all")
        self.detections = []
        self.thread_menu = Thread(target = self._remakeMenu, args = ())
        self.thread_menu.start()
                  
    def _clearePage(self):
        self.c.delete("all")
        self.detections = []
          
    def _addDetection(self):        
        detection = self.frameDetections[self.current]
        self.latestDetection = detection 
        self.detections.append(detection)
        self.latest+=1
        self._nextFrameDetection()
        
    def _returnBack(self):
        if(len(self.detections)>0):
            self.detections.pop(-1)
            if(len(self.detections)>0):
                self.latestDetection = self.detections[-1]
            else:
                self.latestDetection = None
            self.c.delete("images_"+str(self.latest))
            self.latest -=1
            
            self.current = 0
            self.sequenceNumber -= 2*self.difference
            self._nextFrameDetection()
            self._nextDetection()
              
    def _insertDetectionWithText(self,detection):
        tag = "images_"+str(self.latest)
        image = ImageTk.PhotoImage(image=Image.fromarray(detection.image))
        self.__dict__[tag] = image
        self.c.create_image(detection.left,detection.top, tag=tag, image=self.__dict__[tag] , anchor=NW)
        self.c.create_text(detection.left,detection.top, tag=tag, fill="red",font="Times 15 bold", text="\n".join(str(detection.id)), anchor=NW)
        self.c.scale(tag,0,0,self.wscale,self.hscale)
                
    def _insertDetection(self,detection,opacity = False):
        tag = "images_"+str(self.latest)
        img = Image.fromarray(detection.image)
        width, height = img.size
        coef = self.coeficient
        img = img.resize((int(self.wscale*width*coef),int(self.hscale*height*coef)), Image.ANTIALIAS)
        if(opacity):
            img.putalpha(50)    
        image = ImageTk.PhotoImage(image=img)
        self.__dict__[tag] = image
        self.c.create_image(detection.left,detection.top, tag=tag, image=self.__dict__[tag] , anchor=NW)
        self.c.scale(tag,0,0,self.wscale,self.hscale)
        
    def _nextDetection(self):
        if(self.current+1 >= len(self.frameDetections)):
            self._nextFrameDetection()
        else:
            self.current +=1
        detection = self.frameDetections[self.current]
        self._insertDetection(detection)
        
    def _prevDetection(self):
        if(self.current>0):
            self.current -=1
        else:
            return
        detection = self.frameDetections[self.current]
        self._insertDetection(detection)
               
    def _distance(self, detection):
        det1 = detection
        det2 = self.latestDetection 
        if(not det2):
            return 1
        x = det1.center_x - det2.center_x
        y = det1.center_y - det2.center_y
        _distance = math.sqrt(x**2+y**2) 
        return _distance

    def _prevFrameDetection(self):
        if(self.sequenceNumber - self.difference<0):
            return
        self.root.config(cursor="wait")
        self.head = 0
        self.current = 0

        self._clearTextInput(self.seqence_text)
        self._insertTextInput(self.seqence_text,self.sequenceNumber)        

        #To avoid a making special function to load previous detections, wi will load 10 previous sequnces
        self.sequenceNumber -= self.difference*10
        while(self.sequenceNumber<=0):
            self.sequenceNumber += self.difference
            
        self.frameDetections = self._loadFrameBySeqNmCached()
        self.sequenceNumber += self.difference*9
        self.frameDetections = self._loadFrameBySeqNmCached()
        while(len(self.frameDetections)<=0 and (self.sequenceNumber - self.difference)>0 ):
            self.sequenceNumber -= self.difference
            self.frameDetections = self._loadFrameBySeqNmCached()
        
        while(len(self.frameDetections)<=0):
            self.sequenceNumber += self.difference
            self.frameDetections = self._loadFrameBySeqNmCached()
        self.frameDetections = sorted(self.frameDetections, key=lambda x: self._distance(x)) 
        self.root.config(cursor="")
        detection = self.frameDetections[self.current]
        self._insertDetection(detection)
    
    def _nextFrameDetection(self):
        self.root.config(cursor="wait")
        self.head = 0
        self.current = 0
        self.sequenceNumber += self.difference
        self._clearTextInput(self.seqence_text)
        self._insertTextInput(self.seqence_text,self.sequenceNumber)        
        if(self.maximumSequenceNumber > self.sequenceNumber):
            self.frameDetections = self._loadFrameBySeqNmCached()
        else:
            self.sequenceNumber -= self.difference
        while(len(self.frameDetections)<=0 and self.maximumSequenceNumber >self.sequenceNumber + self.difference):
            self.sequenceNumber += self.difference
            self.frameDetections = self._loadFrameBySeqNmCached()
        if(len(self.frameDetections)<=0):
            while(len(self.frameDetections)<=0 and (self.sequenceNumber - self.difference)>0 ):
                self.sequenceNumber -= self.difference
                self.frameDetections = self._loadFrameBySeqNmCached()
        self.frameDetections = sorted(self.frameDetections, key=lambda x: self._distance(x)) 
        self.root.config(cursor="")
        detection = self.frameDetections[self.current]
        self._insertDetection(detection)
    
    def _loadFrameBySeqNmCached(self):
        
        if(self.sequenceNumber in self.cachedDetsLOCK):
            if(not self.sequenceNumber in self.cachedDets):
                self.thread.join()
                
            if(self.sequenceNumber in self.startNextBlock):
                maximum =10
                seq = self.latestActualSequenceNumber
                self.thread = Thread(target = self._moreFetch, args = (0,maximum,maximum,seq))
                self.thread.start()
                self.startNextBlock=[seq+i*self.difference for i in range(int(maximum/2),maximum)]
                self.latestActualSequenceNumber=seq+maximum*self.difference


            return self.cachedDets[self.sequenceNumber].detections
        size = 3
        maximum =10
        self._moreFetch(0,size,size,self.sequenceNumber)
        self.thread = Thread(target = self._moreFetch, args = (size,maximum,maximum-size,self.sequenceNumber))
        self.thread.start()
        self.startNextBlock=[self.sequenceNumber+i*self.difference for i in range(int(maximum/2),maximum)]
        self.latestActualSequenceNumber=self.sequenceNumber+10*self.difference
        return self.cachedDets[self.sequenceNumber].detections
    
    def _moreFetch(self,frm,to,size,seq):
        self.cachedDetsLOCK.extend([seq+i*self.difference for i in range(frm,to)])
        lst = [str(seq+i*self.difference) for i in range(frm,to)]
        nums = "("+', '.join(lst)+")"
        
        try:
            dets = Controler.loadMultipleFrameBySeqNm(self.camera,nums,size)
        except Exception as e:
            print('message: '+ str(e))
            dets = [] 
        
        defaultEmpty = {}
        if not dets:
            for i in lst:
                self.cachedDets[i]=[]
            return []
        
        defaultEmpty.update(dets)
        self.cachedDets.update(defaultEmpty)
         
    def _jumpToSeq(self):
        self.sequenceNumber = int(self.seqence_text.get("1.0",END))
        self.root.config(cursor="wait")
        self.head = 0
        self.current = 0
        self._clearTextInput(self.seqence_text)
        self._insertTextInput(self.seqence_text,self.sequenceNumber)        
        
        self.frameDetections = self._loadFrameBySeqNmCached()
        while(len(self.frameDetections)<=0 and self.maximumSequenceNumber >self.sequenceNumber + self.difference):
            self.sequenceNumber += self.difference
            self.frameDetections = self._loadFrameBySeqNmCached()
        self.frameDetections = sorted(self.frameDetections, key=lambda x: self._distance(x)) 
        self.root.config(cursor="")
        detection = self.frameDetections[self.current]
        self._insertDetection(detection)
        
    def _setDiff(self):
        self.difference = int(self.difference_text.get("1.0",END))
        
    def _detectionRemove(self):
        self.root.config(cursor="wait")
        try:
            to_remove = int(self.detectionRemove_text.get("1.0",END))
            Controler.removeDetectionFromTrajectory(self.selectedTrajectory,to_remove)
        except Exception as e:
            print('message: '+ str(e))
            return 
        self._squareTrajectory()
        self.root.config(cursor="")
        
    def _restartCanvas(self):
        self.c.delete("all")
        self.detections = []
        self.head = 0
        self.current = 0
        self.latest = 0 
        
    def _displayTrajectory(self):
        self.root.config(cursor="wait")
        trajectory = self.annotated_variable.get()
        trajectory = self.ids_to_trajectories[trajectory]
        self.selectedTrajectory = trajectory
        self._restartCanvas()
              
        try:
            detections = Controler.loadAnnotatedTrajectories(trajectory)
        except Exception as e:
            print('message: '+ str(e))
            detections = []
        
        self.detections = detections
        for detection in detections:
            self._insertDetection(detection)
            self.latest+=1
        if(detections):
            self.sequenceNumber = Controler.getSequenceNumber(detections[-1].frame)
            self._clearTextInput(self.seqence_text)
            self._insertTextInput(self.seqence_text,self.sequenceNumber)     
        self.root.config(cursor="")
        
    def _squareTrajectory(self):
        self.root.config(cursor="wait")
        trajectory = self.annotated_variable.get()
        trajectory = self.ids_to_trajectories[trajectory]
        self.selectedTrajectory = trajectory
        self._restartCanvas()
        
        try:
            detections = Controler.loadAnnotatedTrajectories(trajectory)
        except Exception as e:
            print('message: '+ str(e))
            detections = []
            
        self.detections = detections
        left = 0
        top = 0
        maxTop =0 
        for detection in detections:
            tag = "images_"+str(self.latest)
            image = ImageTk.PhotoImage(image=Image.fromarray(detection.image))
            self.__dict__[tag] = image
            self.c.create_image(left,top, tag=tag, image=self.__dict__[tag] , anchor=NW)
            self.c.create_text(left,top, tag=tag, fill="red",font="Times 15 bold", text="\n".join(str(detection.id)), anchor=NW)
            #self.c.scale(tag,0,0,self.wscale,self.hscale)
            self.latest+=1
            
            left += detection.width +10
            maxTop = max(detection.height,maxTop) 
            if(left+5*(detection.width) >= self.width):
                left = 0
                top += maxTop*1.5
                maxTop = 0 

        self.root.config(cursor="")
                
    def _deleteTrajectory(self):
        trajectory = self.annotated_variable.get()
        trajectory = self.ids_to_trajectories[trajectory]
        self.selectedTrajectory = trajectory
        
        try:
            Controler.deleteAnnotatedTrajectories(trajectory)
        except Exception as e:
            print('message: '+ str(e))
            return
        
        self.thread_menu = Thread(target = self._remakeMenu, args = ())
        self.thread_menu.start()
        
    def _remakeMenu(self):
        camera = self.camera
        try:
            annotated_trajs = Controler.loadAnnotatedTrajectoriesInfo(camera)
        except Exception as e:
            print('message: '+ str(e))
            annotated_trajs = []
        
        self.annotated_OPTIONS = []
        self.ids_to_trajectories = {}
        for i in annotated_trajs:
            id = i[0]
            comment = i[1]
            msg = str(id)+" - "+str(comment)
            self.annotated_OPTIONS.append(msg)
            self.ids_to_trajectories[msg] = id
        self.annotated_variable = StringVar(self.root)
        self.annotated_variable.set(self.annotated_OPTIONS[0]) # default value
        
        
        if(len(self.annotated_OPTIONS)>0):
            if self.annotated_menu:
                self.annotated_menu.destroy()
            self.annotated_menu= OptionMenu(self.root, self.annotated_variable, *self.annotated_OPTIONS)
            self.annotated_menu.grid(sticky="nsew",padx=self.padding,pady=self.padding,row=3, column=1)
             
    #ORIGINAL        
    def paint(self, event):
        self.line_width = self.choose_size_button.get()
        paint_color = 'white' if self.eraser_on else self.color
        if self.old_x and self.old_y:
            self.c.create_line(self.old_x, self.old_y, event.x, event.y,
                               width=self.line_width, fill=paint_color,
                               capstyle=ROUND, smooth=TRUE, splinesteps=36)
        self.old_x = event.x
        self.old_y = event.y
        
    def reset(self, event):
        self.old_x, self.old_y = None, None   
        
    def setup(self):
        self.old_x = None
        self.old_y = None
        self.line_width = self.choose_size_button.get()
        self.color = self.DEFAULT_COLOR
        self.eraser_on = False
        
        self.c.bind('<B1-Motion>', self.paint)
        self.c.bind('<ButtonRelease-1>', self.reset)     
    
        
        