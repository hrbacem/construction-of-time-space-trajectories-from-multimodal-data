#!/bin/sh

# ffmpeg -i input.mp4 -ss 00:00:00 -t 00:01:00 -an -c:v copy -c:a copy output1.mp4 #TEMPLATE TO REMOVE AUDIO AND TRANSFORM TO MP4 

# if connection is unstabble -> ./script.sh & disown
for VARIABLE in  kradez_pravo.mp4 # list of videos  

do
        echo $VARIABLE
        date >> output
        echo $VARIABLE >> output
        sudo docker run -v=/mnt/data:/mnt/data --rm --gpus all lived ./LivED -w "/mnt/data/SSD weights/resnet34_small.pth" -c $VARIABLE -e file:/mnt/data/videos/$VARIABLE
        date >> output
done
