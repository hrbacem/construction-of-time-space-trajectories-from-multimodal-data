# EXAMPLE
In this text, we would like to describe one configuration file that we are currently using. 
In the following JSON configuration, we have commented on almost all the information that should be handy to users.
Also, the idea of configuration is in the documentation file.
The data of this configuration is in three blocks: metadata - basic information about configuration, loadFrames- how to load data from the database, and generator of the trajectories. Generators are in a tree form (in this file, only a chain) and are evaluated from the bottom to the top and should be written in the same way. First, define how to cluster detections, later how to cluster short trajectories and at the end, how to cluster partial trajectories. 
## How to comment 
To comment configuration file and keep syntax highlighting, we will use this format -"#":"# THIS IS A COMMENT (Text of comment is in upper case because of readability.) #".  
The following information is also defined in the documentation. This example is here to describe the properties of the running example.

## Example
As an example, we will comment seccam.json file:
```json
{
    "metadata":{
       "generator":"MATEJUV GENERATOR","#":"# This a place to define a name of the configuration. #", 
       "description":" THIS IS A PLACE TO DESCRIBE THE CONFIGURATION - FOR EXAMPLE - WHAT EXACTLY ARE WE TESTING OR WHAT METHODS ARE WE USING."
    },
     "#":"# PLACE TO DEFINE DATA HOW TO LOAD DATA FROM THE DATABASE. #",
     "loadFrames":{  
       "frames":-1,"#":"# HOW MANY FRAMES TO LOAD FROM DB.  IF -1, LOAD THEM ALL. #",
       "perSecond":12,"#":"# HOW MANY FRAMES LOAD PER SECOND.  IF -1  LOAD THEM ALL. #",
        "skip":0,"#":"# HOW MANY FRAMES SKIP FROM THE BEGINING OF THE VIDEO. #",
        "classes":["PERSON"],"#":"# SUPPORTED CLASSES BY THIS CONFIGURATION #",
        "#":"# IN SOME CASES IS A WAY MORE EFFICIENT TO LOAD DATA FROM DB IN SMALLER PARTS(CHUNKS). THIS BLOCK IS HERE TO DEFINE HOW TO DO IT. IF IT IS NOT PRESENT, DATA ARE LOADED AS ONE BLOCK. #",
        "loadAndMerge":{
          "maxLoad":1000,"#":"# THIS DEFINE A MAXIMAL NUMBER OF FRAMES THAT WE LOAD FROM DB AND TRANSFORM IN TRAJECTORIES - CHUNK #", 
          "overlap":30,"#":"# THE OVERLAP - NUMBER OF FRAMES - OF TWO FOLLOWING CHUNKS #",
          "concatSize":2,"#":"# HOW MANY CHUNKS TO MERGE AND CONCAT ITS TRAJECTORIES #",
          "#":"# GENERATED CHUNKS HAVE TO BE MERGED, AND ITS TRAJECTORIES HAVE TO BE CONNECTED - CONNECTOR DO THIS OPERATION  #",
          "connector":{
          "#":"# THIS SECTION IS A TREE OF GENERATORS(IN OUR CASE, ONLY CHAIN) THAT IS USED AFTER THE TREE BELOW GENERATES TRAJECTORIES IN ONE CHUNK. #",
          "#":"# HERE WE WILL DESCRIBE ONLY THE TRAJECTORY TrajectoryTransformer BECAUSE THE REST IS ALREADY DESCRIBED BELOW IN MAIN GENERATOR#",
          "#":"# GENERATOR TrajectoryTransformer -RUN ALL TRANSFORMER ON TRAJECTORIES #",
            "TrajectoryTransformer":{
               "#":"# LIST OF TRANSFORMERS TO BE RUN  #",
               "transformators":[
                  "#":"# THIS TRANSFORMER IS UPGRADED CLUSTER FUNCTION, THAT IS TRYING TO CLUSTER MORE AND MORE TRAJECTORIES UNTILL GENERATOR HITS THE  THRESHOLD OR THERE ARE NO MORE TRAJECTORIES TO CONNECT #",    
                  {"transformator":"Connectors.ContinualityConnector","params":{
                    "#":"# COMPARATORS TO USE DURING THE CONNECTING #",
                    "#":"# COMMENTS ON THE OTHER PARTS ARE THE SAME AS BELOW - SEE BELOW #",
                    "comparators":[
                        {"comparator":"TimeComparator.TimeComparatorForTrajectories"},
                     {
                        "#":"# THIS COMPARATOR IS HERE TO MAKE A COMPARISON FASTER - FIRST THING THAT WE CHECK IS THAT TRAJECTORIES ARE CONNECTABLE - DO NOT HAVE DETECTIONS IN ONE FRAME - IF THEY ARE NOT CONNECTABLE, WE CAN JUMP ON THE NEXT TRAJECTORIES.  #",
                        "comparator":"ClassComparator.MergableComparatorForTrajectories"},
                     {"comparator":"HistogramComparator.HistogramComparatorForTrajectoriesVerified",
                       "params":{
                          "threshold":0.80,
                          "pick":"connect",
                          "size":8,
                          "crop":0.05,
                          "minV":0.25
                       }
                    },
                    {"comparator":"DistanceComparator.DistanceToSpeedComparatorForTrajectories",
                     "params":{
                       "tolerance":0.5,
                       "maxDiff":0.5,
                       "minProb":0
                     }
                     }
                  ],
                  "classify":{
                     "classifier":"Classification.MeanClassification",
                     "params":{
                        "threshold":0.1
                     }
                  }
                  }
               }
               ],
               "trajectories":[
                  {
                     "TrajectoriesToTrajectories":{
                        "splitByGrid":{
                           "numberOfGridParts":4,
                           "windowsSize":2
                        },
                         "comparators":[
                            {"comparator":"ClassComparator.MergableComparatorForTrajectories"},
                            {"comparator":"SizeComparator.SizeComparatorForTrajectories","params":{"maxDiff":0.6,"tolerance":0.55,"minProb":0}},
                            {"comparator":"HistogramComparator.HistogramComparatorForTrajectoriesVerified",
                              "params":{
                                 "threshold":0.95,
                                 "pick":"connect",
                                 "size":5,
                                 "crop":0.05,
                                 "minV":0.25
                              }
                           },
                           {"comparator":"DistanceComparator.DistanceToSpeedComparatorForTrajectories",
                            "params":{
                              "tolerance":0.45,
                              "maxDiff":0.5,
                              "minProb":0
                            }
                            },      
                           {"comparator":"ConnectabilityComparator.ComplexComparatorForTrajectories",
                            "params":{
                               "bufferSize":6,
                               "predictionSize":8,
                               "maxAngle":30
                               }
                            },
                            {"comparator":"DistanceComparator.DistanceToSizeComparatorForTrajectories",
                               "params":{
                                  "times":1,
                                  "minProb":0,
                                  "tolerance":1
                               }
                            } 
                         ],
                         "classify":{
                            "classifier":"Classification.MeanClassification",
                            "params":{
                               "threshold":0.5
                            }
                         },
                         "trajectories":[
                            {
                              "TrajectoryGetter":{}
                            }
                         ]
                      } 
                  }
               ]
            }    
         }
        }
     },
     "#":"# THE MAIN GENERATOR TREE (IN OUR CASE CHAIN) THAT GENERATE TRAJECTORIES FROM LOADED DETECTIONS #",
     "TrajectoriesToTrajectories":{
      "splitByGrid":{
         "numberOfGridParts":4,
         "windowsSize":2
      },
       "comparators":[
          {"comparator":"ClassComparator.MergableComparatorForTrajectories"},
          {"comparator":"SizeComparator.SizeComparatorForTrajectories","params":{"maxDiff":0.6,"tolerance":0.55,"minProb":0}},
          {"comparator":"HistogramComparator.HistogramComparatorForTrajectoriesVerified",
            "params":{
               "threshold":0.95,
               "pick":"connect",
               "size":5,
               "crop":0.05,
               "minV":0.25
            }
         },
         {"comparator":"DistanceComparator.DistanceToSpeedComparatorForTrajectories",
          "params":{
            "tolerance":0.45,
            "maxDiff":0.5,
            "minProb":0
          }
          },      
         {"comparator":"ConnectabilityComparator.ComplexComparatorForTrajectories",
          "params":{
             "bufferSize":6,
             "predictionSize":8,
             "maxAngle":30
             }
          },
          {"comparator":"DistanceComparator.DistanceToSizeComparatorForTrajectories",
             "params":{
                "times":1,
                "minProb":0,
                "tolerance":1
             }
          } 
       ],
       "classify":{
          "classifier":"Classification.MeanClassification",
          "params":{
             "threshold":0.5
          }
       },
       "trajectories":[
          {
            "#":"# TrajectoriesToTrajectories IS HERE TO TAKE A TRAJECTORIES AND MERGE THEM INTO LONGER TRAJECTORIES #",
            "#":"# THE COMPARATORS ARE A BIT DIFFERENT - WE CAN USE A MORE INFORMATION #",
            "#":"# THE PARAMETERS ARE ALMOST THE SAME ASI IN THE OTHER GENERATORS -> SEE THERE. IN THIS PART, WE WILL DESCRIBE ONLY SOME OF THEM #",
            "TrajectoriesToTrajectories":{
              "splitByGrid":{
                 "numberOfGridParts":16,
                 "windowsSize":2
              },
               "comparators":[
                  {"comparator":"ClassComparator.MergableComparatorForTrajectories"},
                  {"comparator":"SizeComparator.SizeComparatorForTrajectories","params":{"maxDiff":0.3,"tolerance":0.1,"minProb":0}},
                  { "#":"# THIS ONE COMPARATOR - ALSO CHECKS THAT  HISTOGRAMS IN THE MIDDLE OF TRAJECTORY IS SIMILAR AT THE END/START  #",
                     "comparator":"HistogramComparator.HistogramComparatorForTrajectoriesVerified",
                    "params":{
                       "threshold":0.7,
                       "pick":"connect",
                       "size":3,
                       "crop":0,
                       "minV":0.25
                    }
                 },
                 {"#":"# THIS COMPARATOR IS HERE TO VERIFY THAT THE TRAJECTORIES ARE CONNECTABLE FROM A GEOMETRY POINT OF VIEW #",
                 "#":"# WE TEST IF ONE TRAJECTORY IS AIMING THE DIRECTION NEXT IS STARTING OR IF THEY ARE OVER EACH OTHER AND SO ON.#",
                 "#":"# SIDE NOTE FOR TEAM - THIS COMPARATOR IS HERE (IN A SYSTEM) AS A RESULT OF MULTIPLE TEAM MEETINGS AS A RESULT OF MULTIPLE REQUIREMENTS #",
                  "comparator":"ConnectabilityComparator.ComplexComparatorForTrajectories",
                  "params":{
                     "#":"# BUFFER SIZE - SIZE OF AREA AROUND A POINT/LINE/SECTION  #",
                     "bufferSize":6,
                     "#":"# A SIZE IN WHICH SHOULD START/END OF TRAJECTORY SHOULD BE#",
                     "predictionSize":8,
                     "#":"# ANGLE OF AREA TO CHECK FOR THE FUTURE TRAJECTORIES  #",
                     "maxAngle":30
                     }
                  },
                  {"comparator":"DistanceComparator.DistanceToSizeComparatorForTrajectories",
                     "params":{
                        "times":0.5,
                        "minProb":0,
                        "tolerance":0.4
                     }
                  }              
               ],
               "classify":{
                  "classifier":"Classification.MeanClassification",
                  "params":{
                     "threshold":0.5
                  }
               },
               "trajectories":[
                  {
                    "#":"# THIS GENERATORS TRANSFORM FRAMES WITH DETECTIONS TO BASIC TRAJECTORIES #",
                     "#":"# THIS GENERATOR WILL BE EVALUATE AS A FIRST #",
                     "#":"# WE HAVE ALMOST NO DATA, SO THIS GENERATOR SHOULD BE WRITEN TO CONNECT ONLY \"100%\" MATCHES   #",
                    "DetectionsToTrajectories":{
                      "chunkSize":20,"#":"# FROM HOW MANY FRAMES EXTRACT DETECTIONS AND PUT IN ONE LIST (CHUNK) - DETECTIONS TO COMPARE AND TRANSFORM TO TRAJECTORIES  #",
                      "overlap":1,"#":"# HOW MANY FRAMES SHARE BETWEEN TWO CHUNKS - 0 OR 1 - OTHER VARIANTS DOESNT MAKE SENSE AND CAUSE A PROBLEMS#",
                      "numberOfGridParts":16,"#":"# THE VIDEO FRAME WILL BE SPLIT TO THE 16 COLUMNS AND ROWS. DETECTIONS ARE GOING TO BE COMPARED ONLY WITH DETECTIONS FROM THE SAME CELL OR -+1 NEIGHBOURHOOD #",
                      "#":"# THE LIST OF COMPARATORS TO USE TO COMPARE TWO DETECTIONS  #",
                      "comparators":[
                          {"comparator":"HistogramComparator.HistogramComparatorForDetections", "#":"# THE NAME OF CLASS THAT WORK aS COMPARATOR - COMPARE HISTOGRAMS OF TWO IMGS#",
                          "#":"# PARAMETERS GIVEN TO HISTOGRAM COMPARATOR - FOR OTHER COMPARATORS IT IS ALMOST SAME - WILL BE COMMENTED ONLY A NEW DATA  #",
                          "params":{
                          "threshold":0.9,"#":"# THE LOWEST PROBABILITY TO USE - LOWER VALUE WILL BE IGNORED #",
                          "minV":0.25,"#":"# VALUE TO USE IN INTERPOLATION #",
                          "crop":0.2,"#":"# THE PERCENTUAL PART OF IMG TO BE CUT OFF BEFORE HISTOGRAM COMPARISON #"
                          }},
                          
                          {"comparator":"SizeComparator.SizeComparatorForDetections", "#":"# COMPARE SIZE OF TWO DETECTIONS #",
                          "params":{
                           "#":"# THIS PARAMETERS AND ITS MEANING IS DEFINED IN DOCUMENTATION - BUT IN SHORT: #",
                           "maxDiff":0.3, "#":"# THE MAXIMAL DIFFERENT OF RATIO ->OTHERWISE RETUN MINIMAL PROBABILITY #",
                           "tolerance":0.3, "#":"# THE TOLERANCE - RETURN 100% #",
                           "minProb":0, "#":"# THE MINIMAL PROBABILITY TO RETURN - WHEN WE WANT TO AVOID RETURNING THE 0   #",
                           }},,
                          {
                           "#":"# THIS APPROACH IS HERE BECAUSE - IN SOME CASES, THE DETECTOR RETURN MULTIPLE CLASSES FOR ONE OBJECT. FOR EXAMPLE, A TRUCK IS A SUBGROUP OF CARS AND THE DETECTION IS SOMETIMES LABELED AS A CAR AND SOMETIMES AS A TRUCK (FOR ONE OBJECT). TO HANDLE THIS PROBLEM, WE CAN DEFINE IN THESE COMPARATOR CATEGORIES AND THEIR PENALIZATION  - IN THE CURRENT STATE, WE ARE WORKING MAINLY WITH HUMANS, SO WE DO NOT HAVE TO BOTHER WITH IT.  #",
                           "comparator":"ClassComparator.ClassComparatorForDetections"},
                          {
                           "#":"# THE DISTANCE COMPARATOR - WE DO NOT HAVE DATA ABOUT DETECTIONS - SO WE ARE TRYING TO COMPARE THE DISTANCE OF TWO DETECTION IF IT IS POSSIBLE TO GET FROM ONE PLACE TO ANOTHER - MORE INFORMATION CAN BE FOUND IN THE DOCUMENTATION. #",
                           "comparator":"DistanceComparator.DistanceComparatorForDetections","params":{"times":0.6,"tolerance":0.2,"maxDiff":0.4,"minProb":0}}
                      ],
                      "#":"# CLASSIFY THE PROBABILITIES -LIST O VALUES-  TO ONE VALUE - FOR EXAMPLE THIS ONE MeanClassification - TAKE LIST OF PROBABILITIES AND IF CONTAINS 0 -> RETURN 0, OTHERWISE RETURN MEAN VALUE #",
                      "classify":{"classifier":"Classification.MeanClassification","params":{"threshold":0.7}}
                    }
                  }
               ]
            }
          }
       ]
    }
  }
  ```