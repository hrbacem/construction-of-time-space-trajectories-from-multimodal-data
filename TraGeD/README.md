# Traged

The *Traged* is a tool for processing prerecorded data. We have decided
to use a configurable analytic model to achieve our goal. Our method is
built on clustering detections to trajectories or trajectories to longer
trajectories based on real-life features. Detections in the current
state are defined as a timestamp, 2D position in the video and cropped
images from the video.

## Documentation 

The full documentation - User and Technical - can be found in the folder `.\DOCUMENTATION` - documentation.pdf or documentation.md (or as a separated PDF files). 

## Run 
To demonstrate how to run, *Traged* trajectory generation locally after git clone and installing requirements 
- pip install -r requirements.txt, let's explain one example:

    python .\traged.py -c 40 -s ".\configuration_files\close-view.json"

Where `.\configs\seccam.json` is configuration file, *928* is id of
processed video in the database and *INFO* is level of text input. More
information can be found in help `[python .\traged.py -h]` or in
technical documentation. To obtain a more information for other modules, please run `[python .\interdetecion_generator.py -h]`,`[python .\descriptor_generator.py -h]`. 
For  `descriptor_generator`, `interdetecion_generator`are in files hard wired test data to make easier a first run. 
Example - 
python .\interdetection_generator.py -c 40 -m 2198 -v "Evaluation\\VIDEOS\\duke.mp4" -n "dukeInterdetections" -d True  -l True 
python .\descriptor_generator.py -c 40 -m 2198 -i ".\REFENCE_IMAGE\duke.png" -v True -d False

### Evaluation
The evaluation is in Evaluation folder and, for example, can be run by:
cd Evaluation
python .\evaluation_metrics.py -x tram_2 -m 469_2259.txt
## Important files

* `traged.py` -- The trajectory generator.
* `tests.py` -- A set of unit test for the problematic parts.
* `evaluation.py` -- The program to evaluate our results. 
* `annotation.py` -- The program to make annotations for data evaluating. 
* `clearing.py` -- Place to write python scripts to do basic operations with the database. Configuration retrievin and so on.
* `descriptor_generator.py` -- The descriptor generator.
* `interdetection_generator.py` -- The interdetections generator.



### NOTE
This is a branche for presentation of our result, with focus on `traged`,`interdetections` and `description`. For information on current development, please refer to the developmnet branches.

### CODE and Other
During the development, implementation and research we werent sure about all concepts. Thus some part of provided code can be in naming a little bit altered during the versions, but ecerithing should be easily fixable/reversable. For example classifier was change a on classifier, but in DB configurations is still as classifier.

LOGIN -> In public version are censored login information to Server and DB.


# CONTACT
In need for additional information, pelease contact me on email: mateshrbacek@seznam.cz