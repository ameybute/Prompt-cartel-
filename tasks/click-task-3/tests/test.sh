#!/bin/bash
# Runs after the agent finishes. Writes the reward to /logs/verifier/reward.txt.
mkdir -p /logs/verifier
cd /app
python /tests/grade.py
