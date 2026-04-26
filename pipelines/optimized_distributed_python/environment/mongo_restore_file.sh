#!/bin/bash

URI="mongodb://admin:admin@localhost:27018/"
FILE_DIR="../data/mongo"
FILE_NAME="patients_analysis.agz"

SCRIPT_PATH=$(dirname $(realpath $0))
FILE_PATH="$SCRIPT_PATH/$FILE_DIR/$FILE_NAME"

docker run --rm -it --net host -v $FILE_PATH:/$FILE_NAME mongo:7.0.8-jammy mongorestore --uri $URI --drop --gzip --archive=/$FILE_NAME
