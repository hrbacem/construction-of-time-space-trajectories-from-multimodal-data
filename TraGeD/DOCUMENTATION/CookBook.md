# MANUAL:
## Detections for the video 
Described in the makeDetections.sh
 
## Docker for traged
get all packages - Create a file with requirements:
pipreqs --encoding=utf8  .\TraGeD

Dockerfile:
FROM python:3.8
COPY / /
RUN pip install -r requirements.txt
ENTRYPOINT ["python","/traged.py"]


BUILD:
sudo docker build -t traged .

RUN: 
sudo docker run --rm traged <args>

example:
sudo docker run --rm traged -c 43 -s ./configs/seccam.json -o INFO
sudo docker run --rm traged -c 958 -o INFO -s ./configs/security.json 


REMOVE:
docker images
docker rmi <your-image-id> <your-image-id>

