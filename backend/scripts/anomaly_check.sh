#!/bin/bash

LATENCY=$((RANDOM % 300))

if [ $LATENCY -gt 150 ]; then
  echo "High latency detected: ${LATENCY}ms"
else
  echo "System latency normal: ${LATENCY}ms"
fi
