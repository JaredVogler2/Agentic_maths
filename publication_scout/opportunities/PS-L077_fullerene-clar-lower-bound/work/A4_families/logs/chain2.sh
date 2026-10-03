#!/bin/bash
while kill -0 11677 2>/dev/null; do sleep 10; done
kill -CONT 11509
