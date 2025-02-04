#!/bin/bash

pid=$(sudo lsof -t /dev/rfcomm0)

if [ -n "$pid" ]; then
   sudo kill -9 $pid
   echo "Killed process $pid"
else
   echo "No process"
fi
