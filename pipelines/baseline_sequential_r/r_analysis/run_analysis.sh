#!/bin/sh

echo "Multivariate calculation from ${1} goes to: ${2}"
Rscript r_analysis/multivariate.R $1 $2
