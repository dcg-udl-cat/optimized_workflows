#!/bin/bash

URI="mongodb://admin:admin@localhost:27017/"
DATABASE_NAME="pharmacy_cancer_logical"
COLLECTION_NAME="coxph_patients"

SCRIPT_PATH=$(dirname $(realpath $0))
FILE_PATH="$SCRIPT_PATH/dump"

docker run --rm -it --net host -v $FILE_PATH:/dump mongo:7.0.8-jammy mongodump --uri $URI --authenticationDatabase admin -d $DATABASE_NAME -c $COLLECTION_NAME --gzip --archive=/dump/$COLLECTION_NAME.agz
