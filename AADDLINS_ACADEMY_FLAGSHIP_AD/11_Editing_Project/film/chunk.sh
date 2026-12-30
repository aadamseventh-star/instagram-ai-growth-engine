#!/bin/sh
[ -s "$4.ok" ] || { node render.cjs "$@" && echo ok > "$4.ok"; }
