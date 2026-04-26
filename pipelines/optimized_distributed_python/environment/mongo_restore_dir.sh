#!/bin/bash

URI="mongodb://admin:admin@localhost:27017/"
DIR_PARENT="../data/mongo"
DIR_NAME="cancer_medicine_old"

SCRIPT_PATH=$(dirname $(realpath $0))
DIR_PATH="$SCRIPT_PATH/$DIR_PARENT/$DIR_NAME"

docker run --rm -it --net host -v $DIR_PATH:/$DIR_NAME mongo:7.0.8-jammy mongorestore --uri $URI --drop --gzip --dir /$DIR_NAME